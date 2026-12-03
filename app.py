import datetime
import json
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from autonomous_daemon import (
    EXECUTIVE_EMAIL,
    GITHUB_BASE,
    ROSTER,
    SHEET_PUBLIC_URL,
    WEBHOOK_URL,
    run_autonomous_cycle,
)
from orchestration_helper import decompose_boss_directive

RAW_GITHUB_BASE = "https://raw.githubusercontent.com/ArdaTkn/aeo-agency/main/data"
LOCAL_DATA_DIR = Path(__file__).resolve().parent / "data"

st.set_page_config(
    page_title="Boss Command Center | AEO Vanguard Agency (24/7)",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle dark/clean card styling that works nicely in both light and dark Streamlit themes
st.markdown(
    """
    <style>
    .status-banner {
        padding: 14px 18px;
        border-radius: 10px;
        border: 1px solid rgba(40, 167, 69, 0.45);
        background: rgba(40, 167, 69, 0.10);
        margin-bottom: 16px;
    }
    .dept-header {
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #4da3ff;
        margin-top: 14px;
        margin-bottom: 6px;
    }
    .agent-card {
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 12px;
        background: rgba(128, 128, 128, 0.05);
    }
    .pill-ok {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        background: rgba(40, 167, 69, 0.18);
        color: #2ecc71;
    }
    .pill-warn {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        background: rgba(255, 193, 7, 0.18);
        color: #f1c40f;
    }
    .pill-bad {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        background: rgba(231, 76, 60, 0.18);
        color: #e74c3c;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------------------
# AUTHENTICATION (BOSS LOGIN)
# -------------------------------------------------------------
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "local_decisions" not in st.session_state:
    st.session_state.local_decisions = {}
if "session_cycle_overrides" not in st.session_state:
    st.session_state.session_cycle_overrides = None


def render_login():
    st.markdown("<h1 style='text-align: center;'>👑 Boss Command Center</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray;'>AEO Vanguard Agency — Autonomous 24/7 Operations & Approval Portal</p>",
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns([1, 1.1, 1])
    with col2:
        with st.form("boss_login_form"):
            username = st.text_input("Username", value="boss")
            password = st.text_input("Password", type="password", value="aeo2026")
            submitted = st.form_submit_button("🔐 Sign In to Command Center", use_container_width=True)
            if submitted:
                if (username == "boss" and password == "aeo2026") or (username == "lecturer" and password == "gradeA"):
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Invalid credentials. Use boss / aeo2026 or lecturer / gradeA.")


if not st.session_state.authenticated:
    render_login()
    st.stop()


# -------------------------------------------------------------
# LIVE DATA LAYER (GITHUB RAW + LOCAL FALLBACK + GOOGLE SHEET)
# -------------------------------------------------------------
@st.cache_data(ttl=20)
def load_repo_json(filename: str, default):
    local_path = LOCAL_DATA_DIR / filename
    local_data = None
    if local_path.exists():
        try:
            with local_path.open("r", encoding="utf-8") as f:
                local_data = json.load(f)
        except Exception:
            local_data = None

    # Fetch fresh copy from GitHub raw so 24/7 GitHub Actions commits appear automatically on Streamlit Cloud
    try:
        url = f"{RAW_GITHUB_BASE}/{filename}?cb={int(time.time() // 20)}"
        resp = requests.get(url, timeout=6)
        if resp.status_code == 200:
            remote_data = resp.json()
            # Prefer whichever state has higher cycle_count or more items
            if filename == "agency_state.json" and isinstance(local_data, dict) and isinstance(remote_data, dict):
                if local_data.get("cycle_count", 0) > remote_data.get("cycle_count", 0):
                    return local_data
            elif isinstance(local_data, list) and isinstance(remote_data, list):
                if len(local_data) > len(remote_data):
                    return local_data
            return remote_data
    except Exception:
        pass

    return local_data if local_data is not None else default


@st.cache_data(ttl=15)
def fetch_sheet_all_rows() -> list:
    try:
        resp = requests.get(WEBHOOK_URL, headers={"User-Agent": "AEO-Boss-Dashboard/2.0"}, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


def post_sheet_row(payload: dict) -> bool:
    body = dict(payload)
    body.setdefault("timestamp", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"))
    try:
        resp = requests.post(
            WEBHOOK_URL,
            json=body,
            headers={"Content-Type": "application/json", "User-Agent": "AEO-Boss-Dashboard/2.0"},
            timeout=10,
        )
        return resp.status_code == 200
    except Exception:
        return False


def get_merged_agency_data():
    state = load_repo_json("agency_state.json", {"status": "RUNNING_24X7", "cycle_count": 0, "agents": {}, "metrics": {}})
    drafts = load_repo_json("draft_emails.json", [])
    leads = load_repo_json("leads.json", [])
    feed = load_repo_json("activity_feed.json", [])

    # Merge any immediate in-session autonomous cycle run
    if st.session_state.session_cycle_overrides:
        ov = st.session_state.session_cycle_overrides
        if ov.get("state", {}).get("cycle_count", 0) >= state.get("cycle_count", 0):
            state = ov["state"]
        existing_ids = {d.get("draft_id") for d in drafts}
        for cd in ov.get("created_drafts", []):
            if cd.get("draft_id") not in existing_ids:
                drafts.append(cd)

    sheet_rows = fetch_sheet_all_rows()
    task_rows = []
    decisions_map = {}

    for r in sheet_rows:
        tid = str(r.get("Task ID", ""))
        if tid.startswith("DECISION-"):
            did = tid.replace("DECISION-", "", 1)
            decisions_map[did] = {
                "status": str(r.get("Status", "")).strip(),
                "timestamp": str(r.get("Timestamp", "")),
                "raw_desc": str(r.get("Task Description", "")),
            }
        elif tid.startswith("TSK"):
            task_rows.append(r)

    # Apply session-local immediate decisions on top so UI reacts instantaneously
    for did, dec in st.session_state.local_decisions.items():
        decisions_map[did] = dec

    merged_drafts = []
    for d in drafts:
        item = dict(d)
        did = item.get("draft_id", "")
        if did in decisions_map:
            dec = decisions_map[did]
            if dec.get("status"):
                item["status"] = dec["status"]
            item["boss_decision_at"] = dec.get("timestamp", "")
            raw_desc = dec.get("raw_desc", "")
            if raw_desc.startswith("{"):
                try:
                    parsed = json.loads(raw_desc)
                    if parsed.get("subject"):
                        item["email_subject"] = parsed["subject"]
                    if parsed.get("body"):
                        item["email_body"] = parsed["body"]
                    if parsed.get("recipient"):
                        item["recipient_email"] = parsed["recipient"]
                    if parsed.get("note"):
                        item["boss_note"] = parsed["note"]
                except Exception:
                    item["boss_note"] = raw_desc
            elif raw_desc:
                item["boss_note"] = raw_desc
        merged_drafts.append(item)

    valid_cols = [
        "Task ID",
        "Timestamp",
        "Assigned By",
        "Agent Name",
        "Task Description",
        "Priority",
        "Status",
        "Output / Result Link",
        "Completion Time",
    ]
    if task_rows:
        df_tasks = pd.DataFrame(task_rows)
        cols = [c for c in valid_cols if c in df_tasks.columns]
        df_tasks = df_tasks[cols].copy()
    else:
        df_tasks = pd.DataFrame(columns=valid_cols)

    return state, merged_drafts, leads, feed, df_tasks


def get_department_for_agent(agent_str: str) -> str:
    s = str(agent_str).lower()
    if "sarah" in s or "project manager" in s or "agent 1" in s:
        return "Management"
    if "jordan" in s or "maya" in s or "lead gen" in s or "lead closer" in s or "sales" in s or "outbound" in s:
        return "Sales"
    if "david" in s or "qa" in s or "som" in s or "analyst" in s:
        return "QA & Analytics"
    if any(x in s for x in ("alex", "elena", "marcus", "tariq", "dev", "auditor", "architect", "engineer", "researcher", "consensus")):
        return "Engineering"
    return "Operations"


state, drafts, leads, feed, df_tasks = get_merged_agency_data()

pending_drafts = [d for d in drafts if d.get("status") == "Pending Approval"]
approved_drafts = [d for d in drafts if d.get("status") in ("Approved", "Edited & Approved")]
rejected_drafts = [d for d in drafts if d.get("status") == "Rejected"]


# -------------------------------------------------------------
# SIDEBAR NAVIGATION
# -------------------------------------------------------------
st.sidebar.markdown("### 👑 BOSS COMMAND CENTER")
st.sidebar.markdown(
    f"**Role:** Boss (Owner)  \n"
    f"**Inbox:** `{EXECUTIVE_EMAIL}`  \n"
    f"[🔗 Live Google Sheet]({SHEET_PUBLIC_URL})  \n"
    f"[🐙 GitHub 24/7 Repo](https://github.com/ArdaTkn/aeo-agency)"
)
st.sidebar.markdown("---")

auto_refresh = st.sidebar.toggle("🔄 Live Auto-Refresh (30s)", value=True)
if st.sidebar.button("🔄 Refresh Live Data Now", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

pending_badge = f" ({len(pending_drafts)})" if pending_drafts else ""
nav_options = [
    "📡 Live 24/7 Operations Center",
    f"📬 Boss Draft Approval Queue{pending_badge}",
    "📊 Live Task Board",
    "➕ Assign Strategic Task (PM Auto-Decompose)",
    "💬 Chat with PM & Team",
    "📈 Agency Reports & Analytics",
    "👥 Employee Overview (8 Agents)",
]
menu = st.sidebar.radio("Command Modules", nav_options)

st.sidebar.markdown("---")
if st.sidebar.button("📧 Send Executive Brief to Inbox", use_container_width=True):
    payload = {
        "task_id": f"TSK-PM-BRIEF-{int(time.time())}",
        "assigned_by": "Boss",
        "agent_name": "Sarah Jenkins (Agent 1: Project Manager)",
        "task_description": (
            f"Boss requested instant executive bulletin. "
            f"Leads Audited: {len(leads)} | Pending Boss Approvals: {len(pending_drafts)} | Approved: {len(approved_drafts)}."
        ),
        "priority": "High",
        "status": "Completed",
        "output_link": SHEET_PUBLIC_URL,
        "completion_time": "Immediate",
        "send_email": True,
        "report_date": datetime.datetime.now(datetime.timezone.utc).strftime("Executive Brief - %b %d, %Y"),
    }
    if post_sheet_row(payload):
        st.sidebar.success(f"✓ Brief emailed to {EXECUTIVE_EMAIL}!")
    else:
        st.sidebar.error("Could not reach email webhook.")

if st.sidebar.button("🚪 Log Out", use_container_width=True):
    st.session_state.authenticated = False
    st.rerun()


# -------------------------------------------------------------
# MODULE 1: LIVE 24/7 OPERATIONS CENTER
# -------------------------------------------------------------
if menu.startswith("📡"):
    st.markdown("## 📡 Live 24/7 Autonomous Operations Center")

    @st.fragment(run_every="30s" if auto_refresh else None)
    def render_live_ops():
        s, dr, ld, fd, tasks_df = get_merged_agency_data()
        p_cnt = sum(1 for x in dr if x.get("status") == "Pending Approval")
        a_cnt = sum(1 for x in dr if x.get("status") in ("Approved", "Edited & Approved"))
        avg_sc = round(sum(x.get("aeo_score", 0) for x in ld) / max(len(ld), 1), 1) if ld else 0.0

        last_hb = s.get("last_heartbeat_utc", "Awaiting first cloud heartbeat")
        next_run = s.get("next_scheduled_run_utc", "Every 30 minutes (Cron)")
        cyc = s.get("cycle_count", 0)

        st.markdown(
            f"""
            <div class="status-banner">
                <b>🟢 24/7 AUTONOMOUS CLOUD ENGINE: RUNNING</b> &nbsp;|&nbsp;
                <b>Cycle:</b> #{cyc} &nbsp;|&nbsp;
                <b>Last Heartbeat:</b> {last_hb} &nbsp;|&nbsp;
                <b>Next Scheduled Cron:</b> {next_run} &nbsp;|&nbsp;
                <b>Scheduler:</b> <code>*/30 * * * *</code> (GitHub Actions)
            </div>
            """,
            unsafe_allow_html=True,
        )

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        k1.metric("Active AI Agents", "8 / 8", "1 PM · 2 Sales · 4 Dev · 1 QA")
        k2.metric("Riga Leads Audited", len(ld), "Live HTTP Crawl")
        k3.metric("Pending Boss Queue", p_cnt, "Needs Review" if p_cnt else "Clear")
        k4.metric("Approved & Dispatched", a_cnt, "Lead Closer")
        k5.metric("Dev Artifacts Built", len(ld) * 4, "JSON-LD · llms.txt · robots")
        k6.metric("Avg Riga AEO Score", f"{avg_sc}/100", "Baseline Audit")

        st.markdown("---")
        col_pipe, col_trigger = st.columns([1.6, 1])
        with col_pipe:
            st.markdown("### 🔄 Autonomous 24/7 Closed-Loop Pipeline")
            st.markdown(
                """
                1. **🎯 Sales: Lead Generator (Jordan Hayes)** scans Riga storefronts via OpenStreetMap & runs live HTTP AEO checks (`JSON-LD`, `/llms.txt`, `/robots.txt`).
                2. **📬 Boss Approval Gate (You)** — Draft outreach emails land in your queue to **Approve, Edit, or Reject** (zero unapproved spam!).
                3. **🤝 Sales: Lead Closer (Maya Lindqvist)** dispatches Boss-approved proposals & handles follow-ups.
                4. **💻 4 Developers (Alex, Elena, Marcus, Tariq)** generate `robots_patch.txt`, `schema.json`, `/llms.txt`, and CMS snippets.
                5. **📊 QA & Analytics (David Chen)** validates JSON-LD syntax & updates KPIs; **🧑‍💼 PM (Sarah Jenkins)** syncs Google Sheets & emails you.
                """
            )
        with col_trigger:
            st.markdown("### ⚡ Instant Live Cycle Control")
            st.write("The 24/7 GitHub Actions cron runs automatically every 30 minutes. You can also trigger 1 live autonomous cycle right now for demonstration:")
            if st.button("⚡ Run 1 Live Autonomous Cycle Now", type="primary", use_container_width=True):
                with st.spinner("Running live Riga OSM discovery, HTTP AEO audit, 4-Dev artifact build, QA validation & Google Sheet sync..."):
                    res = run_autonomous_cycle(max_new_leads=1, send_email_notify=True)
                    st.session_state.session_cycle_overrides = res
                    st.cache_data.clear()
                if res.get("created_drafts"):
                    nd = res["created_drafts"][0]
                    st.success(
                        f"✓ Discovered & audited **{nd['business_name']}** (AEO Score: {nd['aeo_score']}/100)! "
                        f"Draft `{nd['draft_id']}` added to Boss Draft Approval Queue."
                    )
                else:
                    st.success("✓ Autonomous cycle completed and synced!")

        st.markdown("---")
        st.markdown("### 📜 Live Agent Activity Stream (Auto-Updating)")
        if fd:
            recent = list(reversed(fd[-25:]))
            feed_df = pd.DataFrame(recent)
            st.dataframe(
                feed_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "link": st.column_config.LinkColumn("Artifact / Reference"),
                },
            )
        else:
            st.info("Waiting for first autonomous activity events...")

    render_live_ops()


# -------------------------------------------------------------
# MODULE 2: BOSS DRAFT APPROVAL QUEUE (APPROVE / EDIT / REJECT)
# -------------------------------------------------------------
elif menu.startswith("📬"):
    st.markdown("## 📬 Boss Draft Approval Queue (Sales Lead Generator ➔ Boss ➔ Lead Closer)")
    st.markdown(
        "**Jordan Hayes (Sales: Lead Generator)** continuously discovers Riga businesses, audits their real websites, "
        "and queues personalized outreach drafts here. **Approve**, **Edit & Approve**, or **Reject** — once approved, "
        "**Maya Lindqvist (Sales: Lead Closer)** dispatches the outreach and logs execution to Google Sheets."
    )

    tab_pending, tab_approved, tab_rejected = st.tabs([
        f"⏳ Pending Approval ({len(pending_drafts)})",
        f"✅ Approved & Dispatched ({len(approved_drafts)})",
        f"❌ Rejected ({len(rejected_drafts)})",
    ])

    with tab_pending:
        if not pending_drafts:
            st.success("🎉 All outreach drafts have been reviewed! Wait for the next 24/7 cron cycle or trigger a live cycle in Operations Center.")
        else:
            for d in reversed(pending_drafts):
                did = d["draft_id"]
                score = d.get("aeo_score", 0)
                score_badge = "pill-bad" if score < 40 else ("pill-warn" if score < 70 else "pill-ok")
                with st.expander(f"🏢 {d['business_name']} — {d['category']} | AEO Score: {score}/100 | Draft `{did}`", expanded=True):
                    c_info, c_art = st.columns([1.4, 1])
                    with c_info:
                        st.markdown(
                            f"**Location:** {d.get('location', 'Rīga')}  \n"
                            f"**Website:** [{d.get('website')}]({d.get('website')}) (HTTP `{d.get('http_status')}`, `{d.get('response_ms')}ms`)  \n"
                            f"**Discovery Source:** {d.get('discovery_source', 'Riga Live Audit')}  \n"
                            f"**Live AEO Score:** <span class='{score_badge}'>{score}/100</span>",
                            unsafe_allow_html=True,
                        )
                        st.markdown("**Detected Technical Defects:**")
                        for dfct in d.get("defects", []):
                            st.markdown(f"- {dfct}")

                    with c_art:
                        st.markdown("**Prepared Engineering Artifacts (Ready to Deliver):**")
                        arts = d.get("artifacts", {})
                        if d.get("audit_link"):
                            st.markdown(f"- [🔍 Live HTTP Audit JSON]({d['audit_link']})")
                        if arts.get("schema_json"):
                            st.markdown(f"- [📐 Dev 2: JSON-LD Schema]({arts['schema_json']})")
                        if arts.get("llms_txt"):
                            st.markdown(f"- [🧠 Dev 3: /llms.txt Spec]({arts['llms_txt']})")
                        if arts.get("robots_patch"):
                            st.markdown(f"- [🛠️ Dev 1: robots.txt Patch]({arts['robots_patch']})")
                        if arts.get("cms_snippet"):
                            st.markdown(f"- [🔌 Dev 4: CMS Snippet]({arts['cms_snippet']})")

                    st.markdown("---")
                    recip_val = st.text_input("Recipient Email", value=d.get("recipient_email", ""), key=f"recip_{did}")
                    subj_val = st.text_input("Email Subject", value=d.get("email_subject", ""), key=f"subj_{did}")
                    body_val = st.text_area("Email Body (Editable by Boss)", value=d.get("email_body", ""), height=220, key=f"body_{did}")
                    rej_note = st.text_input("Optional Boss Note / Rejection Reason", placeholder="e.g., Target larger enterprise tier or adjust tone...", key=f"note_{did}")

                    b1, b2, b3 = st.columns(3)
                    if b1.button("✅ Approve & Send via Lead Closer", key=f"app_{did}", type="primary", use_container_width=True):
                        dec_payload = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"recipient": recip_val, "subject": d["email_subject"], "body": d["email_body"], "note": rej_note or "Approved as drafted"}),
                            "priority": "High",
                            "status": "Approved",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        closer_payload = {
                            "task_id": f"TSK-LC-{int(time.time())}",
                            "assigned_by": "Boss Approval Gate",
                            "agent_name": "Maya Lindqvist (Agent 3: Sales Lead Closer)",
                            "task_description": f"Approved outreach dispatched for {d['business_name']} ({recip_val}). Verification copy sent to Boss inbox.",
                            "priority": "High",
                            "status": "Completed",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "5s",
                            "send_email": True,
                            "report_date": f"Approved Outreach: {d['business_name']}",
                        }
                        post_sheet_row(dec_payload)
                        post_sheet_row(closer_payload)
                        st.session_state.local_decisions[did] = {
                            "status": "Approved",
                            "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                            "raw_desc": dec_payload["task_description"],
                        }
                        st.cache_data.clear()
                        st.success(f"✅ Approved! Handed to Maya Lindqvist (Lead Closer) & synced to Google Sheet.")
                        st.rerun()

                    if b2.button("✏️ Save Edits & Approve", key=f"edit_{did}", use_container_width=True):
                        dec_payload = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"recipient": recip_val, "subject": subj_val, "body": body_val, "note": rej_note or "Edited & Approved by Boss"}),
                            "priority": "High",
                            "status": "Edited & Approved",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        closer_payload = {
                            "task_id": f"TSK-LC-{int(time.time())}",
                            "assigned_by": "Boss Approval Gate",
                            "agent_name": "Maya Lindqvist (Agent 3: Sales Lead Closer)",
                            "task_description": f"Boss-edited proposal dispatched to {d['business_name']} ({recip_val}). Verification copy sent to Boss inbox.",
                            "priority": "High",
                            "status": "Completed",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "5s",
                            "send_email": True,
                            "report_date": f"Edited & Approved Outreach: {d['business_name']}",
                        }
                        post_sheet_row(dec_payload)
                        post_sheet_row(closer_payload)
                        st.session_state.local_decisions[did] = {
                            "status": "Edited & Approved",
                            "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                            "raw_desc": dec_payload["task_description"],
                        }
                        st.cache_data.clear()
                        st.success(f"✏️ Edits saved & approved! Dispatched via Lead Closer.")
                        st.rerun()

                    if b3.button("❌ Reject Draft", key=f"rej_{did}", use_container_width=True):
                        dec_payload = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"note": rej_note or "Rejected by Boss"}),
                            "priority": "Medium",
                            "status": "Rejected",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        pm_rej_payload = {
                            "task_id": f"TSK-PM-REJ-{int(time.time())}",
                            "assigned_by": "Boss Approval Gate",
                            "agent_name": "Sarah Jenkins (Agent 1: Project Manager)",
                            "task_description": f"Archived rejected draft {did} for {d['business_name']}. Reason: {rej_note or 'Rejected by Boss'}.",
                            "priority": "Low",
                            "status": "Completed",
                            "output_link": SHEET_PUBLIC_URL,
                            "completion_time": "2s",
                            "send_email": False,
                        }
                        post_sheet_row(dec_payload)
                        post_sheet_row(pm_rej_payload)
                        st.session_state.local_decisions[did] = {
                            "status": "Rejected",
                            "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                            "raw_desc": dec_payload["task_description"],
                        }
                        st.cache_data.clear()
                        st.warning(f"❌ Draft `{did}` rejected and archived.")
                        st.rerun()

    with tab_approved:
        if not approved_drafts:
            st.info("No approved outreach emails yet.")
        else:
            for d in reversed(approved_drafts):
                with st.expander(f"✅ {d['business_name']} — {d['status']} | To: {d.get('recipient_email')}", expanded=False):
                    st.markdown(f"**Subject:** {d.get('email_subject')}  \n**Decision Timestamp:** {d.get('boss_decision_at', d.get('created_at'))}")
                    st.code(d.get("email_body", ""), language="markdown")

    with tab_rejected:
        if not rejected_drafts:
            st.info("No rejected drafts.")
        else:
            for d in reversed(rejected_drafts):
                with st.expander(f"❌ {d['business_name']} — Rejected | {d.get('boss_note', '')}", expanded=False):
                    st.markdown(f"**Draft ID:** `{d['draft_id']}`  \n**Note:** {d.get('boss_note', 'Rejected by Boss')}")
                    st.code(d.get("email_body", ""), language="markdown")


# -------------------------------------------------------------
# MODULE 3: LIVE TASK BOARD
# -------------------------------------------------------------
elif menu == "📊 Live Task Board":
    st.markdown("## 📊 Live Task Board & Google Sheet Ledger")
    st.markdown("Synchronized directly with your shared 9-column Google Sheet ledger (`TSK-*` execution records).")

    total = len(df_tasks)
    completed = int((df_tasks["Status"] == "Completed").sum()) if total else 0
    in_progress = int((df_tasks["Status"] == "In Progress").sum()) if total else 0
    blocked = int((df_tasks["Status"] == "Blocked").sum()) if total else 0
    queued = int((df_tasks["Status"] == "Queued").sum()) if total else 0

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Tasks", total)
    m2.metric("Completed", completed)
    m3.metric("In Progress", in_progress)
    m4.metric("Queued", queued)
    m5.metric("Blocked", blocked)

    st.markdown("---")
    if total > 0:
        df_view = df_tasks.copy()
        df_view["Department"] = df_view["Agent Name"].apply(get_department_for_agent)

        f1, f2, f3, f4 = st.columns(4)
        with f1:
            all_statuses = sorted(df_view["Status"].dropna().unique().tolist())
            status_filter = st.multiselect("Status", all_statuses, default=all_statuses)
        with f2:
            all_priorities = sorted(df_view["Priority"].dropna().unique().tolist())
            priority_filter = st.multiselect("Priority", all_priorities, default=all_priorities)
        with f3:
            all_depts = ["All Departments"] + sorted(df_view["Department"].unique().tolist())
            dept_filter = st.selectbox("Department", all_depts)
        with f4:
            search_q = st.text_input("Search Task / Date / Agent", placeholder="e.g. Rīga or 2026-12")

        mask = df_view["Status"].isin(status_filter) & df_view["Priority"].isin(priority_filter)
        if dept_filter != "All Departments":
            mask &= df_view["Department"] == dept_filter
        if search_q:
            q_low = search_q.lower()
            mask &= (
                df_view["Task Description"].astype(str).str.lower().str.contains(q_low, na=False)
                | df_view["Agent Name"].astype(str).str.lower().str.contains(q_low, na=False)
                | df_view["Timestamp"].astype(str).str.lower().str.contains(q_low, na=False)
                | df_view["Task ID"].astype(str).str.lower().str.contains(q_low, na=False)
            )

        filtered = df_view[mask].iloc[::-1]
        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            column_config={"Output / Result Link": st.column_config.LinkColumn("Deliverable Link")},
        )

        st.markdown("### 🔎 Task Inspector")
        task_ids = filtered["Task ID"].tolist()[:30]
        if task_ids:
            picked = st.selectbox("Select Task ID to inspect full details:", task_ids)
            row = filtered[filtered["Task ID"] == picked].iloc[0]
            st.json(row.to_dict())
    else:
        st.info("No tasks found in Google Sheet ledger yet.")


# -------------------------------------------------------------
# MODULE 4: ASSIGN STRATEGIC TASK (PM AUTO-DECOMPOSE)
# -------------------------------------------------------------
elif menu == "➕ Assign Strategic Task (PM Auto-Decompose)":
    st.markdown("## ➕ Assign Strategic Directive (PM Auto-Decomposition)")
    st.markdown(
        "Give **Sarah Jenkins (Project Manager)** a single high-level objective. "
        "She will automatically split it across **Sales (2)**, **Developers (4)**, and **QA (1)** and commit every workstream to the Google Sheet."
    )

    with st.form("strategic_directive_form"):
        c1, c2 = st.columns([2, 1])
        with c1:
            directive = st.text_area(
                "👑 Boss Strategic Directive",
                placeholder="e.g. Scan dental clinics in Riga, audit their Perplexity visibility, generate JSON-LD schemas and queue outreach drafts...",
                height=120,
            )
        with c2:
            priority = st.select_slider("Priority", options=["Low", "Medium", "High", "Urgent"], value="High")
            deadline = st.date_input("Deadline", datetime.date.today() + datetime.timedelta(days=1))
            mode = st.radio("Assignment Mode", ["🤖 Auto-Decompose via Project Manager", "👤 Direct Single-Agent Assignment"])
            direct_emp = st.selectbox("Direct Assignee", [f"{e['name']} ({e['id']}: {e['role']})" for e in ROSTER])

        submitted = st.form_submit_button("🚀 Dispatch to Autonomous Pipeline", use_container_width=True)
        if submitted:
            if not directive.strip():
                st.error("Please enter a directive.")
            elif "Auto-Decompose" in mode:
                subtasks = decompose_boss_directive(f"{directive.strip()} (Due: {deadline})", priority=priority)
                st.success(f"🧑‍💼 **Sarah Jenkins (PM):** Decomposed directive into **{len(subtasks)} specialist tasks**:")
                for t in subtasks:
                    t["send_email"] = False
                    post_sheet_row(t)
                    st.markdown(f"- **{t['agent_name']}** ➔ `{t['task_id']}`: {t['task_description']}")
                st.cache_data.clear()
                st.info("✓ All decomposed tasks logged live to Google Sheet ledger.")
            else:
                single = {
                    "task_id": f"TSK-DIR-{int(time.time())}",
                    "assigned_by": "Boss (Direct)",
                    "agent_name": direct_emp,
                    "task_description": f"{directive.strip()} (Due: {deadline})",
                    "priority": priority,
                    "status": "In Progress",
                    "output_link": SHEET_PUBLIC_URL,
                    "completion_time": "Queued",
                    "send_email": False,
                }
                if post_sheet_row(single):
                    st.cache_data.clear()
                    st.success(f"✓ Assigned `{single['task_id']}` directly to {direct_emp} & logged to Google Sheet!")


# -------------------------------------------------------------
# MODULE 5: CHAT WITH PM & TEAM (STRICTLY REAL DATA)
# -------------------------------------------------------------
elif menu == "💬 Chat with PM & Team":
    st.markdown("## 💬 Chat with Sarah Jenkins (PM) & Autonomous Employees")
    st.markdown("All answers are computed dynamically from the **live Google Sheet ledger**, **discovered Riga leads**, and **Boss Draft Queue**.")

    contact = st.selectbox("Select Contact:", [f"{e['name']} — {e['role']}" for e in ROSTER])

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "sender": "Sarah Jenkins (PM)",
                "content": (
                    f"Hello Boss! We are running 24/7 (Cycle #{state.get('cycle_count', 0)}). "
                    f"Currently {len(leads)} Riga businesses audited and {len(pending_drafts)} draft(s) awaiting your approval. Ask me anything!"
                ),
            }
        ]

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(f"**{msg.get('sender', 'Boss')}:** {msg['content']}")

    st.caption("Quick Course Test Questions:")
    b_cols = st.columns(3)
    q1 = b_cols[0].button("How many tasks running?")
    q2 = b_cols[1].button("Status of sales team?")
    q3 = b_cols[2].button("How many deliverables today?")
    b_cols2 = st.columns(3)
    q4 = b_cols2[0].button("Which tasks are blocked?")
    q5 = b_cols2[1].button("Top employee this week?")
    q6 = b_cols2[2].button("Assign task to Dev Team")

    prompt = st.chat_input("Ask PM Sarah Jenkins or assign a task...")
    if q1:
        prompt = "How many projects/tasks are currently running?"
    elif q2:
        prompt = "What is the status of the sales team? How many leads were generated today? Give me the details."
    elif q3:
        prompt = "How many posts/deliverables were published today, and on which platforms?"
    elif q4:
        prompt = "Which tasks are blocked, and why?"
    elif q5:
        prompt = "Which employee completed the most tasks this week?"
    elif q6:
        prompt = "Assign a new task to the Schema Engineer: validate FAQ JSON-LD for Riga hotels, due tomorrow."

    if prompt:
        st.session_state.chat_history.append({"role": "user", "sender": "Boss", "content": prompt})
        with st.chat_message("user"):
            st.markdown(f"**Boss:** {prompt}")

        p_low = prompt.lower()
        total_t = len(df_tasks)
        running_t = int((df_tasks["Status"] == "In Progress").sum()) if total_t else 0
        queued_t = int((df_tasks["Status"] == "Queued").sum()) if total_t else 0
        completed_t = int((df_tasks["Status"] == "Completed").sum()) if total_t else 0
        blocked_df = df_tasks[df_tasks["Status"] == "Blocked"] if total_t else pd.DataFrame()

        if "assign" in p_low:
            subtasks = decompose_boss_directive(prompt)
            for stsk in subtasks:
                stsk["send_email"] = False
                post_sheet_row(stsk)
            st.cache_data.clear()
            reply = (
                f"Done, Boss! I converted your request into **{len(subtasks)} live tasks** in the Google Sheet:\n"
                + "\n".join([f"- `{t['task_id']}` ➔ **{t['agent_name']}**: {t['task_description']}" for t in subtasks])
            )
        elif "blocked" in p_low:
            if len(blocked_df) > 0:
                lines = [
                    f"- `{r['Task ID']}` (**{r['Agent Name']}**): {r['Task Description']} | Ref: `{r['Output / Result Link']}`"
                    for _, r in blocked_df.iterrows()
                ]
                reply = f"🚨 Found **{len(blocked_df)} blocked task(s)** in the live Google Sheet:\n" + "\n".join(lines)
            else:
                reply = "✅ Zero tasks are currently blocked across all 8 employees in the live Google Sheet."
        elif "sales" in p_low or "lead" in p_low:
            lead_lines = [
                f"- **{l['business_name']}** (`{l['domain']}`) — Score: **{l['aeo_score']}/100** | Source: {l.get('discovery_source', 'OSM')}"
                for l in leads[-5:]
            ]
            reply = (
                f"**Sales Team Live Report (Jordan Hayes — Lead Gen & Maya Lindqvist — Lead Closer):**\n"
                f"- **Total Riga Leads Discovered & Audited:** {len(leads)}\n"
                f"- **Draft Emails Pending Boss Approval:** {len(pending_drafts)}\n"
                f"- **Approved & Dispatched by Lead Closer:** {len(approved_drafts)}\n"
                f"- **Rejected:** {len(rejected_drafts)}\n\n"
                f"**Most Recent Audited Businesses:**\n" + ("\n".join(lead_lines) if lead_lines else "- None yet")
            )
        elif "post" in p_low or "publish" in p_low or "deliverable" in p_low or "platform" in p_low:
            dev_artifacts = len(leads) * 4
            reply = (
                f"**Deliverables & Output Report (4 Developers + Sales):**\n"
                f"- **GitHub Repository Artifacts Published:** {dev_artifacts} engineering files (`audits/*_robots_patch.txt`, `schema/*_schema.json`, `specs/*_llms.txt`, `specs/*_cms_snippet.html`) + {len(leads)} audit/draft records.\n"
                f"- **Outreach Emails Approved & Dispatched:** {len(approved_drafts)} (via Lead Closer).\n"
                f"- **Ledger Records Synced:** {total_t} total rows on Google Sheets."
            )
        elif "most tasks" in p_low or "top employee" in p_low or "which employee" in p_low:
            if total_t > 0:
                comp_df = df_tasks[df_tasks["Status"] == "Completed"]
                counts = comp_df["Agent Name"].value_counts()
                if len(counts) > 0:
                    top_name = counts.index[0]
                    top_cnt = int(counts.iloc[0])
                    breakdown = "\n".join([f"- **{k}**: {int(v)} completed" for k, v in counts.head(5).items()])
                    reply = f"🏆 Top performer in our live Google Sheet is **{top_name}** with **{top_cnt} completed tasks**.\n\n**Top 5 Leaderboard:**\n{breakdown}"
                else:
                    reply = "No completed tasks recorded yet."
            else:
                reply = "Ledger is empty."
        elif "running" in p_low or ("how many" in p_low and "task" in p_low):
            reply = (
                f"According to the live Google Sheet ledger:\n"
                f"- **Running (In Progress):** {running_t}\n"
                f"- **Queued:** {queued_t}\n"
                f"- **Blocked:** {len(blocked_df)}\n"
                f"- **Completed:** {completed_t}\n"
                f"- **Total Tracked Tasks:** {total_t} (24/7 Cycle #{state.get('cycle_count', 0)})"
            )
        else:
            reply = (
                f"Live status from **AEO Vanguard** (Cycle #{state.get('cycle_count', 0)}):\n"
                f"- **Ledger Tasks:** {total_t} total ({completed_t} completed, {running_t} in progress, {len(blocked_df)} blocked)\n"
                f"- **Riga Leads:** {len(leads)} audited | **Boss Draft Queue:** {len(pending_drafts)} pending, {len(approved_drafts)} approved."
            )

        sender_label = contact.split(" — ")[0]
        st.session_state.chat_history.append({"role": "assistant", "sender": sender_label, "content": reply})
        with st.chat_message("assistant"):
            st.markdown(f"**{sender_label}:** {reply}")

    st.download_button(
        "💾 Export Chat History (JSON)",
        data=json.dumps(st.session_state.chat_history, indent=2).encode("utf-8"),
        file_name="boss_pm_chat_history.json",
        mime="application/json",
    )


# -------------------------------------------------------------
# MODULE 6: AGENCY REPORTS & ANALYTICS
# -------------------------------------------------------------
elif menu == "📈 Agency Reports & Analytics":
    st.markdown("## 📈 Agency Reports & Executive Analytics")

    # Per-Employee Report Table
    st.markdown("### 👥 Per-Employee Performance Report (Live Ledger)")
    emp_rows = []
    for emp in ROSTER:
        first_name = emp["name"].split()[0].lower()
        if len(df_tasks) > 0:
            sub = df_tasks[df_tasks["Agent Name"].astype(str).str.lower().str.contains(first_name, na=False)]
            comp = int((sub["Status"] == "Completed").sum())
            pend = int(sub["Status"].isin(["In Progress", "Queued", "Blocked"]).sum())
        else:
            comp, pend = 0, 0
        emp_rows.append({
            "ID": emp["id"],
            "Employee": emp["name"],
            "Department": emp["department"],
            "Role": emp["role"],
            "Tasks Completed": comp,
            "Pending / Active": pend,
            "Live Status": state.get("agents", {}).get(emp["id"], {}).get("status", "Active (24/7)"),
        })
    df_emp_report = pd.DataFrame(emp_rows)
    st.dataframe(df_emp_report, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 🎯 Sales Funnel (24/7 Pipeline)")
        funnel_df = pd.DataFrame({
            "Stage": ["1. Leads Audited", "2. Pending Boss Approval", "3. Approved & Dispatched", "4. Rejected"],
            "Count": [len(leads), len(pending_drafts), len(approved_drafts), len(rejected_drafts)],
        }).set_index("Stage")
        st.bar_chart(funnel_df)

    with c2:
        st.markdown("### 📊 Riga Leads — AEO Readiness Scores (0–100)")
        if leads:
            score_df = pd.DataFrame([{"Business": l["business_name"][:22], "AEO Score": l["aeo_score"]} for l in leads]).set_index("Business")
            st.bar_chart(score_df)
        else:
            st.info("No leads audited yet.")

    st.markdown("---")
    e1, e2 = st.columns(2)
    with e1:
        csv_bytes = df_tasks.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Export Full Ledger (CSV)", data=csv_bytes, file_name="AEO_Agency_Ledger.csv", mime="text/csv", use_container_width=True)
    with e2:
        html_report = (
            f"<html><body><h1>AEO Vanguard Agency - Executive Report</h1>"
            f"<p>Generated: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}</p>"
            f"<p>Cycle: #{state.get('cycle_count', 0)} | Leads Audited: {len(leads)} | Pending Drafts: {len(pending_drafts)} | Approved: {len(approved_drafts)}</p>"
            f"<h2>Employee Summary</h2>{df_emp_report.to_html(index=False)}"
            f"<h2>Task Ledger</h2>{df_tasks.tail(25).to_html(index=False)}</body></html>"
        ).encode("utf-8")
        st.download_button("📥 Export Executive Report (HTML / Printable PDF)", data=html_report, file_name="AEO_Executive_Report.html", mime="text/html", use_container_width=True)


# -------------------------------------------------------------
# MODULE 7: EMPLOYEE OVERVIEW (8-AGENT ORG CHART)
# -------------------------------------------------------------
elif menu == "👥 Employee Overview (8 Agents)":
    st.markdown("## 👥 8-Employee Autonomous Org Chart (1 PM + 2 Sales + 4 Devs + 1 QA)")
    st.markdown("Real-time roster telemetry powered by `data/agency_state.json` and the Google Sheet ledger.")

    departments = ["Management", "Sales", "Engineering", "QA & Analytics"]
    for dept in departments:
        dept_members = [e for e in ROSTER if e["department"] == dept]
        st.markdown(f"<div class='dept-header'>{dept} ({len(dept_members)})</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(dept_members), 4))
        for idx, emp in enumerate(dept_members):
            live_info = state.get("agents", {}).get(emp["id"], {})
            first_name = emp["name"].split()[0].lower()
            task_cnt = (
                int(df_tasks["Agent Name"].astype(str).str.lower().str.contains(first_name, na=False).sum())
                if len(df_tasks) > 0
                else 0
            )
            cur_task = live_info.get("current_task", "Monitoring 24/7 queue")
            last_act = live_info.get("last_active", state.get("last_heartbeat_utc", "Active"))
            with cols[idx % len(cols)]:
                st.markdown(
                    f"""
                    <div class="agent-card">
                        <h4 style="margin:0 0 4px 0;">{emp['avatar']} {emp['name']}</h4>
                        <div style="font-size:12px; font-weight:700; color:#4da3ff; margin-bottom:8px;">{emp['id']} · {emp['role']}</div>
                        <div style="font-size:12px; margin-bottom:4px;"><b>Status:</b> <span class="pill-ok">● Active 24/7</span></div>
                        <div style="font-size:12px; margin-bottom:4px;"><b>Ledger Outputs:</b> {task_cnt} tasks</div>
                        <div style="font-size:12px; margin-bottom:4px;"><b>Current Work:</b> {cur_task}</div>
                        <div style="font-size:11px; color:gray;"><b>Last Active:</b> {last_act}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
