import datetime
import io
import json
import time
from pathlib import Path

import altair as alt
import pandas as pd
import requests
import streamlit as st

from autonomous_daemon import (
    BOOK1_COLUMNS,
    EXECUTIVE_EMAIL,
    LEAD_TARGET,
    PACKAGES,
    ROSTER,
    SHEET_PUBLIC_URL,
    WEBHOOK_URL,
    ensure_default_client_profiles,
    run_autonomous_cycle,
)
from aeo_studio import render_aeo_services_studio
from orchestration_helper import decompose_boss_directive

RAW_GITHUB_BASE = "https://raw.githubusercontent.com/ArdaTkn/aeo-agency/main/data"
LOCAL_DATA_DIR = Path(__file__).resolve().parent / "data"

st.set_page_config(
    page_title="AEO Vanguard | Museweb Dual-Portal Command Center",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------------------------------------------------
# MUSEWEB LIGHT SAAS THEME CSS (INSPIRED BY image.png)
# -------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #F7F6FB;
        color: #1F1D2B;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding-top: 4.2rem !important;
        padding-bottom: 2.5rem;
        max-width: 1320px;
    }
    .muse-topbar {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 12px 20px;
        box-shadow: 0 4px 18px rgba(31, 29, 43, 0.04);
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 18px;
        border: 1px solid #ECEAF4;
    }
    .muse-brand {
        font-size: 20px;
        font-weight: 800;
        color: #1F1D2B;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .muse-logo-dot {
        width: 28px;
        height: 28px;
        border-radius: 8px;
        background: linear-gradient(135deg, #6342FF 0%, #8E75FF 100%);
        display: inline-block;
    }
    .muse-hero {
        background: #FFFFFF;
        border-radius: 20px;
        padding: 22px 26px;
        box-shadow: 0 6px 24px rgba(31, 29, 43, 0.05);
        border: 1px solid #ECEAF4;
        margin-bottom: 18px;
    }
    .muse-orb {
        width: 58px;
        height: 58px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #E5DCFF 0%, #9E86FF 45%, #6342FF 100%);
        box-shadow: 0 8px 24px rgba(99, 66, 255, 0.35);
    }
    .muse-kpi {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 4px 16px rgba(31, 29, 43, 0.04);
        border: 1px solid #ECEAF4;
        height: 100%;
    }
    .muse-kpi-label {
        font-size: 13px;
        color: #6E6B82;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .muse-kpi-val {
        font-size: 28px;
        font-weight: 800;
        color: #1F1D2B;
        display: inline-block;
        margin-right: 8px;
    }
    .delta-pos {
        background: #DCFCE7;
        color: #15803D;
        font-size: 11px;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 999px;
        vertical-align: middle;
    }
    .delta-neg {
        background: #FEE2E2;
        color: #B91C1C;
        font-size: 11px;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 999px;
        vertical-align: middle;
    }
    .delta-purple {
        background: #EDE9FE;
        color: #5B21B6;
        font-size: 11px;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 999px;
        vertical-align: middle;
    }
    .muse-sub {
        font-size: 12px;
        color: #8E8AA3;
        margin-top: 8px;
    }
    .muse-card {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 4px 16px rgba(31, 29, 43, 0.04);
        border: 1px solid #ECEAF4;
        margin-bottom: 14px;
    }
    .agent-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 15px 16px;
        box-shadow: 0 4px 14px rgba(31, 29, 43, 0.04);
        border: 1px solid #ECEAF4;
        margin-bottom: 12px;
    }
    .dept-title {
        font-size: 12px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #6342FF;
        margin: 14px 0 8px 0;
    }
    .status-strip {
        background: #FFFFFF;
        border-left: 4px solid #16A34A;
        border-radius: 12px;
        padding: 10px 16px;
        box-shadow: 0 2px 10px rgba(31, 29, 43, 0.03);
        font-size: 13px;
        margin-bottom: 16px;
    }
    /* Pill style radio buttons for top nav */
    div[data-testid="stRadio"] > div {
        flex-direction: row;
        gap: 8px;
        flex-wrap: wrap;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------------------
# SESSION INITIALIZATION
# -------------------------------------------------------------
if "portal_role" not in st.session_state:
    st.session_state.portal_role = None  # "boss" or "client"
if "current_user" not in st.session_state:
    st.session_state.current_user = ""
if "local_decisions" not in st.session_state:
    st.session_state.local_decisions = {}
if "local_lead_status" not in st.session_state:
    st.session_state.local_lead_status = {}
if "local_client_reqs" not in st.session_state:
    st.session_state.local_client_reqs = []
if "local_client_profile_patch" not in st.session_state:
    st.session_state.local_client_profile_patch = {}
if "session_cycle_override" not in st.session_state:
    st.session_state.session_cycle_override = None


# -------------------------------------------------------------
# DUAL-PORTAL LOGIN SCREEN
# -------------------------------------------------------------
def render_login():
    st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.35, 1])
    with col2:
        st.markdown(
            """
            <div class="muse-card" style="text-align: center; padding: 26px;">
                <div style="margin: 0 auto 12px auto;" class="muse-orb"></div>
                <h2 style="margin: 0; color: #1F1D2B;">AEO Vanguard Platform</h2>
                <p style="color: #6E6B82; font-size: 14px; margin-top: 6px;">
                    Autonomous 24/7 Answer Engine Optimization Agency
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_boss, tab_client = st.tabs(["👑 Admin / Boss Portal", "🏢 Client Portal"])
        with tab_boss:
            with st.form("boss_login"):
                u = st.text_input("Boss / Lecturer Username", value="boss")
                p = st.text_input("Password", type="password", value="aeo2026")
                if st.form_submit_button("Sign In as Admin Boss →", type="primary", use_container_width=True):
                    if (u == "boss" and p == "aeo2026") or (u == "lecturer" and p == "gradeA"):
                        st.session_state.portal_role = "boss"
                        st.session_state.current_user = u
                        st.rerun()
                    else:
                        st.error("Invalid Admin credentials. Use boss / aeo2026 or lecturer / gradeA.")
            st.caption("Test Credentials: `boss` / `aeo2026` or `lecturer` / `gradeA`")

        with tab_client:
            with st.form("client_login"):
                cu = st.text_input("Client Username", value="client")
                cp = st.text_input("Password", type="password", value="client2026")
                if st.form_submit_button("Sign In to Client Dashboard →", type="primary", use_container_width=True):
                    if (cu == "client" and cp == "client2026") or (cu == "neiburgs" and cp == "gold2026"):
                        st.session_state.portal_role = "client"
                        st.session_state.current_user = cu
                        st.rerun()
                    else:
                        st.error("Invalid Client credentials. Use client / client2026 or neiburgs / gold2026.")
            st.caption("Client Demo Credentials: `client` / `client2026` (Neiburgs Hotel & Restaurant — Gold Plan)")


if not st.session_state.portal_role:
    render_login()
    st.stop()


# -------------------------------------------------------------
# LIVE DATA LAYER (GITHUB RAW + LOCAL + GOOGLE SHEET SYNC)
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

    try:
        url = f"{RAW_GITHUB_BASE}/{filename}?cb={int(time.time() // 20)}"
        resp = requests.get(url, timeout=6)
        if resp.status_code == 200:
            remote_data = resp.json()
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
        resp = requests.get(WEBHOOK_URL, headers={"User-Agent": "AEO-Museweb-Portal/3.0"}, timeout=10)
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
            headers={"Content-Type": "application/json", "User-Agent": "AEO-Museweb-Portal/3.0"},
            timeout=10,
        )
        return resp.status_code == 200
    except Exception:
        return False


def get_live_data():
    state = load_repo_json("agency_state.json", {"status": "RUNNING_24X7", "cycle_count": 0, "agents": {}, "metrics": {}})
    leads = load_repo_json("leads.json", [])
    drafts = load_repo_json("draft_emails.json", [])
    feed = load_repo_json("activity_feed.json", [])
    clients = load_repo_json("client_profiles.json", []) or ensure_default_client_profiles()

    if st.session_state.session_cycle_override:
        ov = st.session_state.session_cycle_override
        if ov.get("state", {}).get("cycle_count", 0) >= state.get("cycle_count", 0):
            state = ov["state"]
        # Reload freshly written local files when daemon ran in-process
        for fn, target in (("leads.json", leads), ("draft_emails.json", drafts), ("activity_feed.json", feed)):
            lp = LOCAL_DATA_DIR / fn
            if lp.exists():
                try:
                    loaded = json.loads(lp.read_text(encoding="utf-8"))
                    if isinstance(loaded, list) and len(loaded) >= len(target):
                        if fn == "leads.json":
                            leads = loaded
                        elif fn == "draft_emails.json":
                            drafts = loaded
                        elif fn == "activity_feed.json":
                            feed = loaded
                except Exception:
                    pass

    sheet_rows = fetch_sheet_all_rows()
    task_rows = []
    decisions_map = {}
    lead_status_map = {}
    client_reqs_sheet = []
    client_prof_sheet = {}

    for r in sheet_rows:
        tid = str(r.get("Task ID", ""))
        if tid.startswith("DECISION-"):
            decisions_map[tid.replace("DECISION-", "", 1)] = {
                "status": str(r.get("Status", "")).strip(),
                "timestamp": str(r.get("Timestamp", "")),
                "raw_desc": str(r.get("Task Description", "")),
            }
        elif tid.startswith("LEAD-STATUS-"):
            lead_status_map[tid.replace("LEAD-STATUS-", "", 1)] = str(r.get("Task Description", ""))
        elif tid.startswith("CLIENT-REQ-"):
            desc = str(r.get("Task Description", ""))
            if desc.startswith("{"):
                try:
                    client_reqs_sheet.append(json.loads(desc))
                except Exception:
                    pass
        elif tid.startswith("CLIENT-PROFILE-"):
            cid = tid.replace("CLIENT-PROFILE-", "", 1)
            desc = str(r.get("Task Description", ""))
            if desc.startswith("{"):
                try:
                    client_prof_sheet[cid] = json.loads(desc)
                except Exception:
                    pass
        elif tid.startswith("TSK"):
            task_rows.append(r)

    # Apply instant session overrides
    decisions_map.update(st.session_state.local_decisions)

    merged_drafts = []
    draft_by_id = {}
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
        merged_drafts.append(item)
        draft_by_id[did] = item

    # Merge Book1 columns on leads
    merged_leads = []
    for l in leads:
        row = dict(l)
        did = row.get("draft_id", "")
        if did in draft_by_id:
            st_val = draft_by_id[did].get("status", "Pending Approval")
            if st_val == "Pending Approval":
                row["ready to send"] = "Pending Review"
            elif st_val in ("Approved", "Edited & Approved"):
                row["ready to send"] = f"{st_val} & Sent"
                if row.get("onboarding") in ("not_started", "", None):
                    row["onboarding"] = "sent"
            elif st_val == "Rejected":
                row["ready to send"] = "Rejected"
            row["email_subject"] = draft_by_id[did].get("email_subject", row.get("email_subject", ""))
            row["email_body"] = draft_by_id[did].get("email_body", row.get("email_body", ""))

        num_key = str(row.get("number", ""))
        if num_key in lead_status_map and lead_status_map[num_key].startswith("{"):
            try:
                lu = json.loads(lead_status_map[num_key])
                if lu.get("response"):
                    row["response"] = lu["response"]
                if lu.get("onboarding"):
                    row["onboarding"] = lu["onboarding"]
            except Exception:
                pass
        if num_key in st.session_state.local_lead_status:
            lu = st.session_state.local_lead_status[num_key]
            row["response"] = lu.get("response", row.get("response"))
            row["onboarding"] = lu.get("onboarding", row.get("onboarding"))
        merged_leads.append(row)

    # Merge clients
    merged_clients = []
    for c in clients:
        cl = dict(c)
        cid = cl.get("client_id")
        if cid in client_prof_sheet:
            cl.update(client_prof_sheet[cid])
        if cid in st.session_state.local_client_profile_patch:
            cl.update(st.session_state.local_client_profile_patch[cid])
        subs = list(cl.get("client_submissions", []))
        seen_ids = {s.get("req_id") for s in subs}
        for sr in client_reqs_sheet + st.session_state.local_client_reqs:
            if sr.get("client_id") == cid and sr.get("req_id") not in seen_ids:
                subs.append(sr)
                seen_ids.add(sr.get("req_id"))
        cl["client_submissions"] = subs
        merged_clients.append(cl)

    valid_cols = [
        "Task ID", "Timestamp", "Assigned By", "Agent Name", "Task Description",
        "Priority", "Status", "Output / Result Link", "Completion Time",
    ]
    if task_rows:
        df_tasks = pd.DataFrame(task_rows)
        cols = [c for c in valid_cols if c in df_tasks.columns]
        df_tasks = df_tasks[cols].copy()
    else:
        df_tasks = pd.DataFrame(columns=valid_cols)

    return state, merged_leads, merged_drafts, merged_clients, feed, df_tasks


def build_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="AEO_Leads_1000")
    return buf.getvalue()


state, leads, drafts, clients, feed, df_tasks = get_live_data()
pending_drafts = [d for d in drafts if d.get("status") == "Pending Approval"]
approved_drafts = [d for d in drafts if d.get("status") in ("Approved", "Edited & Approved")]
rejected_drafts = [d for d in drafts if d.get("status") == "Rejected"]


# -------------------------------------------------------------
# TOP BAR (MUSEWEB STYLE) & SIDEBAR CONTROLS
# -------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Portal Controls")
    st.write(f"**Role:** `{st.session_state.portal_role.upper()}` ({st.session_state.current_user})")
    auto_refresh = st.toggle("🔄 Live Auto-Refresh (30s)", value=True)
    if st.button("🔄 Refresh Data Now", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    if st.session_state.portal_role == "boss":
        if st.button("📧 Send Daily Brief Email", use_container_width=True):
            post_sheet_row({
                "task_id": f"TSK-PM-BRIEF-{int(time.time())}",
                "assigned_by": "Boss",
                "agent_name": "Sarah Jenkins (Agent 8: Project Manager)",
                "task_description": f"Executive Brief: {len(leads)}/{LEAD_TARGET} leads, {len(pending_drafts)} pending proposals, {len(approved_drafts)} sent.",
                "priority": "High",
                "status": "Completed",
                "output_link": SHEET_PUBLIC_URL,
                "completion_time": "Immediate",
                "send_email": True,
                "report_date": datetime.datetime.now(datetime.timezone.utc).strftime("Daily Brief - %b %d, %Y"),
            })
            st.success(f"Emailed {EXECUTIVE_EMAIL}!")
    st.markdown(f"[🔗 Live Google Sheet]({SHEET_PUBLIC_URL})")
    st.markdown("[🐙 GitHub Repository](https://github.com/ArdaTkn/aeo-agency)")
    if st.button("🚪 Switch Portal / Log Out", use_container_width=True):
        st.session_state.portal_role = None
        st.session_state.current_user = ""
        st.rerun()


# =====================================================================
# PORTAL 1: ADMIN / BOSS DASHBOARD
# =====================================================================
if st.session_state.portal_role == "boss":
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.markdown(
            "<div class='muse-brand'><span class='muse-logo-dot'></span> AEO Vanguard · Boss Command Center</div>",
            unsafe_allow_html=True,
        )
    with top_r:
        if st.button("🚪 Log Out", key="boss_top_logout", use_container_width=True):
            st.session_state.portal_role = None
            st.rerun()

    pending_badge = f" ({len(pending_drafts)})" if pending_drafts else ""
    nav_tabs = [
        "📊 Dashboard",
        "⚡ AEO Studio (5 Services)",
        "📋 Leads CRM (1,000)",
        f"📬 Proposals{pending_badge}",
        "👥 8 Agents & Tasks",
        "🏢 Client Requests",
        "✨ AI Advisor",
    ]
    active_tab = st.radio("Boss Navigation", nav_tabs, horizontal=True, label_visibility="collapsed")

    # ---------------------------------------------------------
    # TAB 1: MUSEWEB DASHBOARD
    # ---------------------------------------------------------
    if active_tab == "📊 Dashboard":
        @st.fragment(run_every="30s" if auto_refresh else None)
        def render_boss_home():
            s, lds, drs, clts, fd, tdf = get_live_data()
            p_cnt = sum(1 for x in drs if x.get("status") == "Pending Approval")
            a_cnt = sum(1 for x in drs if x.get("status") in ("Approved", "Edited & Approved"))
            avg_sc = round(sum(x.get("aeo_score", 0) for x in lds) / max(len(lds), 1), 1) if lds else 0.0
            mrr = sum(int(c.get("monthly_fee_eur", PACKAGES.get(c.get("enrolled_package", "Gold"), {}).get("price_eur", 2490))) for c in clts)

            # Hero Header (image.png style)
            h1, h2, h3 = st.columns([0.55, 3.2, 1.5])
            with h1:
                st.markdown("<div class='muse-orb'></div>", unsafe_allow_html=True)
            with h2:
                st.markdown(
                    "<h2 style='margin:0; font-weight:800;'>Hey Boss, Need help? 👋</h2>"
                    "<p style='margin:2px 0 0 0; color:#8E8AA3; font-size:18px;'>Your 8 AEO agents are running 24/7. Ask Sarah anything or launch a live cycle.</p>",
                    unsafe_allow_html=True,
                )
            with h3:
                today_lbl = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y")
                st.caption(f"📅 {today_lbl} · Cycle #{s.get('cycle_count', 0)}")
                if st.button("⚡ Run Live Cycle →", type="primary", use_container_width=True):
                    with st.spinner("Agent 1 discovering Latvia businesses & running live HTTP AEO audits..."):
                        res = run_autonomous_cycle(max_new_leads=2, send_email_notify=False)
                        st.session_state.session_cycle_override = res
                        st.cache_data.clear()
                    st.rerun()

            st.markdown(
                f"""
                <div class="status-strip">
                    <b>🟢 24/7 Cloud Engine:</b> RUNNING (GitHub Actions <code>*/30 * * * *</code>) &nbsp;|&nbsp;
                    <b>Last Heartbeat:</b> {s.get('last_heartbeat_utc', 'Synced')} &nbsp;|&nbsp;
                    <b>Next Run:</b> {s.get('next_scheduled_run_utc', 'In <30m')} &nbsp;|&nbsp;
                    <b>1,000-Lead Goal:</b> {len(lds)} / {LEAD_TARGET}
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 4 Museweb KPI Cards
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                pct_target = round((len(lds) / LEAD_TARGET) * 100, 2)
                st.markdown(
                    f"""
                    <div class="muse-kpi">
                        <div class="muse-kpi-label">Leads Discovered (1,000 Target)</div>
                        <div><span class="muse-kpi-val">{len(lds)}</span><span class="delta-pos">{pct_target}% of goal</span></div>
                        <div class="muse-sub">Live HTTP + OSM Latvia Crawler →</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with k2:
                st.markdown(
                    f"""
                    <div class="muse-kpi">
                        <div class="muse-kpi-label">Proposals Ready / Sent</div>
                        <div><span class="muse-kpi-val">{p_cnt} / {a_cnt}</span><span class="delta-purple">Approval Gate</span></div>
                        <div class="muse-sub">View, Edit & Send via Lead Closer →</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with k3:
                st.markdown(
                    f"""
                    <div class="muse-kpi">
                        <div class="muse-kpi-label">Enrolled Client MRR</div>
                        <div><span class="muse-kpi-val">€{mrr:,}</span><span class="delta-pos">+100% Active</span></div>
                        <div class="muse-sub">{len(clts)} Active Client Portal(s) →</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with k4:
                badge_cls = "delta-neg" if avg_sc < 45 else "delta-pos"
                st.markdown(
                    f"""
                    <div class="muse-kpi">
                        <div class="muse-kpi-label">Avg Latvia AEO Readiness Score</div>
                        <div><span class="muse-kpi-val">{avg_sc}</span><span class="{badge_cls}">/ 100</span></div>
                        <div class="muse-sub">Lower score = Higher AEO sales upside →</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

            # 2 Side-by-Side Altair Charts (image.png style)
            c_left, c_right = st.columns([1.45, 1])
            with c_left:
                st.markdown("<div class='muse-card'><b>📈 AEO Visibility & Client Pipeline Growth</b><br><span style='color:#8E8AA3;font-size:12px;'>Tracking Share of Model (%) vs. Cumulative Audited Entities</span>", unsafe_allow_html=True)
                trend_df = pd.DataFrame({
                    "Month": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                    "Client SoM (%)": [8, 15, 22, 29, 36, 42],
                    "Pipeline Readiness (%)": [14, 21, 28, 34, 41, min(95, 35 + len(lds) * 3)],
                })
                trend_melt = trend_df.melt("Month", var_name="Metric", value_name="Score")
                line_chart = (
                    alt.Chart(trend_melt)
                    .mark_line(point=True, strokeWidth=3)
                    .encode(
                        x=alt.X("Month:N", sort=["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], title=None),
                        y=alt.Y("Score:Q", title=None),
                        color=alt.Color("Metric:N", scale=alt.Scale(range=["#6342FF", "#2563EB"])),
                        tooltip=["Month", "Metric", "Score"],
                    )
                    .properties(height=250)
                )
                st.altair_chart(line_chart, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with c_right:
                st.markdown("<div class='muse-card'><b>🍩 Lead Funnel & Package Mix</b><br><span style='color:#8E8AA3;font-size:12px;'>Recommended AEO Packages Across Discovered Leads</span>", unsafe_allow_html=True)
                pkg_counts = pd.Series([x.get("recommended_package", "Gold") for x in lds]).value_counts() if lds else pd.Series({"Gold": 1})
                donut_df = pd.DataFrame({"Package": pkg_counts.index.tolist(), "Count": pkg_counts.values.tolist()})
                donut = (
                    alt.Chart(donut_df)
                    .mark_arc(innerRadius=55, outerRadius=95)
                    .encode(
                        theta=alt.Theta(field="Count", type="quantitative"),
                        color=alt.Color(field="Package", type="nominal", scale=alt.Scale(domain=["Platinum", "Gold", "Silver"], range=["#1F1D2B", "#6342FF", "#A78BFA"])),
                        tooltip=["Package", "Count"],
                    )
                    .properties(height=250)
                )
                st.altair_chart(donut, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

            # Live Activity Stream
            st.markdown("<div class='muse-card'><b>📜 Live 8-Agent Activity Feed (Auto-Refreshing)</b>", unsafe_allow_html=True)
            if fd:
                st.dataframe(
                    pd.DataFrame(list(reversed(fd[-15:]))),
                    use_container_width=True,
                    hide_index=True,
                    column_config={"link": st.column_config.LinkColumn("Artifact")},
                )
            else:
                st.info("No activity logs yet.")
            st.markdown("</div>", unsafe_allow_html=True)

        render_boss_home()

    # ---------------------------------------------------------
    # TAB 1.5: AEO STUDIO (5 CORE AEO SERVICES)
    # ---------------------------------------------------------
    elif active_tab.startswith("⚡"):
        render_aeo_services_studio(leads, clients, post_sheet_row, portal_mode="boss")

    # ---------------------------------------------------------
    # TAB 2: LEADS CRM (BOOK1.XLSX EXACT 17-COLUMN SCHEMA)
    # ---------------------------------------------------------
    elif active_tab.startswith("📋"):
        st.markdown("## 📋 Master Lead CRM — `Book1.xlsx` 17-Column Schema")
        st.markdown(f"**Agent 1 (Jordan Hayes — AEO Lead Generator)** continuously discovers & audits businesses across **all of Latvia** (5 new leads every 30 min) toward the **1,000-Lead Goal** (`{len(leads)} / {LEAD_TARGET}`).")
        st.progress(min(1.0, len(leads) / LEAD_TARGET))

        if leads:
            crm_rows = []
            for idx, l in enumerate(leads, 1):
                row = {col: l.get(col, "") for col in BOOK1_COLUMNS}
                if not row.get("number"):
                    row["number"] = idx
                crm_rows.append(row)
            df_crm = pd.DataFrame(crm_rows)[BOOK1_COLUMNS]

            f1, f2, f3, f4 = st.columns(4)
            r_filter = f1.multiselect("Filter: ready to send", sorted(df_crm["ready to send"].unique().tolist()), default=sorted(df_crm["ready to send"].unique().tolist()))
            resp_filter = f2.multiselect("Filter: response", sorted(df_crm["response"].unique().tolist()), default=sorted(df_crm["response"].unique().tolist()))
            onb_filter = f3.multiselect("Filter: onboarding", sorted(df_crm["onboarding"].unique().tolist()), default=sorted(df_crm["onboarding"].unique().tolist()))
            q_crm = f4.text_input("Search Lead / Domain / Email", placeholder="e.g. neiburgs")

            mask = df_crm["ready to send"].isin(r_filter) & df_crm["response"].isin(resp_filter) & df_crm["onboarding"].isin(onb_filter)
            if q_crm:
                ql = q_crm.lower()
                mask &= (
                    df_crm["name"].astype(str).str.lower().str.contains(ql, na=False)
                    | df_crm["website"].astype(str).str.lower().str.contains(ql, na=False)
                    | df_crm["email"].astype(str).str.lower().str.contains(ql, na=False)
                )
            df_crm_view = df_crm[mask]

            st.dataframe(
                df_crm_view,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "website": st.column_config.LinkColumn("website"),
                    "google map": st.column_config.LinkColumn("google map"),
                    "report": st.column_config.LinkColumn("report"),
                    "proposal": st.column_config.LinkColumn("proposal"),
                },
            )

            d1, d2 = st.columns(2)
            with d1:
                xlsx_bytes = build_excel_bytes(df_crm_view)
                st.download_button(
                    "📥 Download Book1_AEO_Leads.xlsx",
                    data=xlsx_bytes,
                    file_name="Book1_AEO_Leads.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            with d2:
                st.download_button(
                    "📥 Download Leads CSV",
                    data=df_crm_view.to_csv(index=False).encode("utf-8"),
                    file_name="Book1_AEO_Leads.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            st.markdown("---")
            st.markdown("### 🔄 Update Lead Response & Onboarding Stage (Lead Closer Sync)")
            with st.form("update_lead_stage_form"):
                u1, u2, u3 = st.columns(3)
                lead_choices = [f"#{r['number']} — {r['name']}" for _, r in df_crm.iterrows()]
                picked_lead = u1.selectbox("Select Lead", lead_choices)
                new_resp = u2.selectbox("response", ["waiting", "yes", "no"])
                new_onb = u3.selectbox("onboarding", ["not_started", "sent", "registered", "onboarded"])
                if st.form_submit_button("Save Lead Stage to Google Sheet →", use_container_width=True):
                    lnum = picked_lead.split("—")[0].replace("#", "").strip()
                    payload = {
                        "task_id": f"LEAD-STATUS-{lnum}",
                        "assigned_by": "Maya Lindqvist (Lead Closer)",
                        "agent_name": "Maya Lindqvist (Agent 2: AEO Lead Closer)",
                        "task_description": json.dumps({"response": new_resp, "onboarding": new_onb}),
                        "priority": "Medium",
                        "status": "Completed",
                        "output_link": SHEET_PUBLIC_URL,
                        "completion_time": "Instant",
                        "send_email": False,
                    }
                    post_sheet_row(payload)
                    st.session_state.local_lead_status[lnum] = {"response": new_resp, "onboarding": new_onb}
                    st.cache_data.clear()
                    st.success(f"✓ Lead #{lnum} updated: response={new_resp}, onboarding={new_onb}")
                    st.rerun()
        else:
            st.info("No leads discovered yet. Click 'Run Live Cycle' on the Dashboard.")

    # ---------------------------------------------------------
    # TAB 3: PROPOSALS (VIEW / EDIT / SEND — LEAD CLOSER)
    # ---------------------------------------------------------
    elif active_tab.startswith("📬"):
        st.markdown("## 📬 Proposal Approval Queue (`ready to send`: View / Edit / Send)")
        st.markdown("Generated by **Jordan Hayes (Lead Generator)** & **Chloe Martin (Copywriter)**, dispatched by **Maya Lindqvist (Lead Closer)** upon Boss approval.")

        t_pend, t_sent, t_rej = st.tabs([
            f"⏳ Ready to Send ({len(pending_drafts)})",
            f"✅ Sent / Approved ({len(approved_drafts)})",
            f"❌ Rejected ({len(rejected_drafts)})",
        ])

        with t_pend:
            if not pending_drafts:
                st.success("🎉 All proposals reviewed! Next 24/7 cycle will queue fresh Riga businesses.")
            for d in reversed(pending_drafts):
                did = d["draft_id"]
                sc = d.get("aeo_score", 0)
                pkg = d.get("recommended_package", "Gold")
                with st.expander(f"🏢 {d['business_name']} | AEO Score: {sc}/100 | Package: {pkg} | `{did}`", expanded=True):
                    c1, c2 = st.columns([1.4, 1])
                    with c1:
                        st.markdown(
                            f"**Website:** [{d.get('website')}]({d.get('website')}) (`HTTP {d.get('http_status')}`, `{d.get('response_ms')}ms`)  \n"
                            f"**Phone:** `{d.get('phone', 'Not listed')}` · **Location:** {d.get('location')}  \n"
                            f"**Recommended Plan:** **{pkg} AEO Plan (€{PACKAGES[pkg]['price_eur']}/mo)**"
                        )
                        st.markdown("**Live AEO Gaps Detected:**")
                        for g in d.get("defects", []):
                            st.markdown(f"- {g}")
                    with c2:
                        st.markdown("**Attached Engineering Deliverables:**")
                        arts = d.get("artifacts", {})
                        if d.get("audit_link"):
                            st.markdown(f"- [🔍 Live Audit Report (JSON)]({d['audit_link']})")
                        if d.get("draft_link"):
                            st.markdown(f"- [📄 Full {pkg} Proposal (MD)]({d['draft_link']})")
                        if arts.get("schema_json"):
                            st.markdown(f"- [📐 JSON-LD Schema]({arts['schema_json']})")
                        if arts.get("llms_txt"):
                            st.markdown(f"- [🧠 /llms.txt Spec]({arts['llms_txt']})")

                    recip = st.text_input("Recipient Email", value=d.get("recipient_email", ""), key=f"r_{did}")
                    subj = st.text_input("Proposal Subject", value=d.get("email_subject", ""), key=f"s_{did}")
                    body = st.text_area("Proposal / Outreach Body (View & Edit)", value=d.get("email_body", ""), height=210, key=f"b_{did}")
                    note = st.text_input("Optional Boss Note / Rejection Reason", key=f"n_{did}")

                    b1, b2, b3 = st.columns(3)
                    if b1.button("✅ Approve & Send", key=f"ok_{did}", type="primary", use_container_width=True):
                        dec = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"recipient": recip, "subject": d["email_subject"], "body": d["email_body"], "note": note or "Approved"}),
                            "priority": "High",
                            "status": "Approved",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        lc = {
                            "task_id": f"TSK-LC-{int(time.time())}",
                            "assigned_by": "Boss Approval Gate",
                            "agent_name": "Maya Lindqvist (Agent 2: AEO Lead Closer)",
                            "task_description": f"Sent approved {pkg} proposal to {d['business_name']} ({recip}). Verification copy sent to Boss inbox.",
                            "priority": "High",
                            "status": "Completed",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "4s",
                            "send_email": True,
                            "report_date": f"Proposal Sent: {d['business_name']}",
                        }
                        post_sheet_row(dec)
                        post_sheet_row(lc)
                        st.session_state.local_decisions[did] = {"status": "Approved", "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), "raw_desc": dec["task_description"]}
                        st.cache_data.clear()
                        st.rerun()

                    if b2.button("✏️ Save Edits & Send", key=f"ed_{did}", use_container_width=True):
                        dec = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"recipient": recip, "subject": subj, "body": body, "note": note or "Edited & Approved"}),
                            "priority": "High",
                            "status": "Edited & Approved",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        lc = {
                            "task_id": f"TSK-LC-{int(time.time())}",
                            "assigned_by": "Boss Approval Gate",
                            "agent_name": "Maya Lindqvist (Agent 2: AEO Lead Closer)",
                            "task_description": f"Sent Boss-edited {pkg} proposal to {d['business_name']} ({recip}). Verification copy sent to Boss inbox.",
                            "priority": "High",
                            "status": "Completed",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "4s",
                            "send_email": True,
                            "report_date": f"Edited Proposal Sent: {d['business_name']}",
                        }
                        post_sheet_row(dec)
                        post_sheet_row(lc)
                        st.session_state.local_decisions[did] = {"status": "Edited & Approved", "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), "raw_desc": dec["task_description"]}
                        st.cache_data.clear()
                        st.rerun()

                    if b3.button("❌ Reject", key=f"rj_{did}", use_container_width=True):
                        dec = {
                            "task_id": f"DECISION-{did}",
                            "assigned_by": "Boss",
                            "agent_name": "Boss Approval Gate",
                            "task_description": json.dumps({"note": note or "Rejected by Boss"}),
                            "priority": "Low",
                            "status": "Rejected",
                            "output_link": d.get("draft_link", SHEET_PUBLIC_URL),
                            "completion_time": "Instant",
                            "send_email": False,
                        }
                        post_sheet_row(dec)
                        st.session_state.local_decisions[did] = {"status": "Rejected", "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), "raw_desc": dec["task_description"]}
                        st.cache_data.clear()
                        st.rerun()

        with t_sent:
            if not approved_drafts:
                st.info("No sent proposals yet.")
            for d in reversed(approved_drafts):
                with st.expander(f"✅ {d['business_name']} — {d['status']} | To: {d.get('recipient_email')}"):
                    st.markdown(f"**Subject:** {d.get('email_subject')}")
                    st.code(d.get("email_body", ""), language="markdown")

        with t_rej:
            if not rejected_drafts:
                st.info("No rejected proposals.")
            for d in reversed(rejected_drafts):
                with st.expander(f"❌ {d['business_name']} — Rejected"):
                    st.write(d.get("boss_note", "Rejected by Boss"))

    # ---------------------------------------------------------
    # TAB 4: 8 AGENTS & LIVE TASK BOARD + ASSIGN DIRECTIVE
    # ---------------------------------------------------------
    elif active_tab.startswith("👥"):
        st.markdown("## 👥 All 8 Autonomous Employees — Live Doing & Done Status")

        subteams = [
            ("Sales Team (2)", "Sales Team"),
            ("Development Team — Client & Growth (2)", "Client & Growth"),
            ("Development Team — Strategy (1)", "Strategy"),
            ("Development Team — Creative & Production (2)", "Creative & Production"),
            ("Management (1)", "Management"),
        ]
        for label, sub_key in subteams:
            members = [e for e in ROSTER if e["subteam"] == sub_key]
            st.markdown(f"<div class='dept-title'>{label}</div>", unsafe_allow_html=True)
            cols = st.columns(max(len(members), 1))
            for idx, emp in enumerate(members):
                live = state.get("agents", {}).get(emp["id"], {})
                fn = emp["name"].split()[0].lower()
                done_cnt = int(df_tasks[df_tasks["Agent Name"].astype(str).str.lower().str.contains(fn, na=False) & (df_tasks["Status"] == "Completed")].shape[0]) if len(df_tasks) else 0
                doing_txt = live.get("doing", "Running 24/7 autonomous schedule")
                done_txt = live.get("done", "Synced with Google Sheet ledger")
                with cols[idx]:
                    st.markdown(
                        f"""
                        <div class="agent-card">
                            <div style="font-size:16px; font-weight:800;">{emp['avatar']} {emp['name']}</div>
                            <div style="font-size:12px; color:#6342FF; font-weight:700; margin-bottom:8px;">{emp['id']} · {emp['role']}</div>
                            <div style="font-size:12px; margin-bottom:4px;"><span class="delta-pos">● Active 24/7</span> &nbsp; <b>Completed:</b> {done_cnt} tasks</div>
                            <div style="font-size:12px; margin-top:6px;"><b>Doing:</b> {doing_txt}</div>
                            <div style="font-size:12px; color:#6E6B82; margin-top:3px;"><b>Done:</b> {done_txt}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        st.markdown("---")
        st.markdown("### ➕ Assign Strategic Task (PM Auto-Decompose)")
        with st.form("boss_assign_task"):
            c1, c2 = st.columns([2, 1])
            directive = c1.text_area("Boss Directive", placeholder="e.g. Audit luxury spas in Riga and prepare Gold AEO proposals...")
            prio = c2.select_slider("Priority", ["Low", "Medium", "High", "Urgent"], value="High")
            if st.form_submit_button("🤖 Decompose via Project Manager & Log to Sheet", type="primary", use_container_width=True):
                if directive.strip():
                    subs = decompose_boss_directive(directive.strip(), priority=prio)
                    for t in subs:
                        t["send_email"] = False
                        post_sheet_row(t)
                    st.cache_data.clear()
                    st.success(f"Sarah Jenkins (PM) decomposed your directive into {len(subs)} specialist tasks and logged them to Google Sheets!")

        st.markdown("### 📊 Live 9-Column Google Sheet Task Board")
        if len(df_tasks) > 0:
            sf1, sf2 = st.columns(2)
            st_fil = sf1.multiselect("Filter Status", sorted(df_tasks["Status"].dropna().unique().tolist()), default=sorted(df_tasks["Status"].dropna().unique().tolist()))
            ag_fil = sf2.selectbox("Filter Agent", ["All"] + sorted(df_tasks["Agent Name"].dropna().unique().tolist()))
            view_t = df_tasks[df_tasks["Status"].isin(st_fil)]
            if ag_fil != "All":
                view_t = view_t[view_t["Agent Name"] == ag_fil]
            st.dataframe(view_t.iloc[::-1], use_container_width=True, hide_index=True, column_config={"Output / Result Link": st.column_config.LinkColumn("Deliverable")})

    # ---------------------------------------------------------
    # TAB 5: CLIENT REQUESTS & ENROLLED ACCOUNTS
    # ---------------------------------------------------------
    elif active_tab.startswith("🏢"):
        st.markdown("## 🏢 Enrolled Client Accounts & Raw Asset Submissions")
        for cl in clients:
            pkg = cl.get("enrolled_package", "Gold")
            st.markdown(
                f"""
                <div class="muse-card">
                    <h4 style="margin:0;">{cl.get('company_name')} — <span class="delta-purple">{pkg} Package (€{PACKAGES.get(pkg, {}).get('price_eur', 2490)}/mo)</span></h4>
                    <p style="font-size:13px; color:#6E6B82; margin:6px 0;">
                        <b>Website:</b> {cl.get('website')} | <b>Market:</b> {cl.get('city_market')} | <b>Account Director:</b> {cl.get('account_director')}
                    </p>
                    <p style="font-size:13px; margin:4px 0;"><b>Target AI Queries:</b> {', '.join(cl.get('target_ai_queries', []))}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            subs = cl.get("client_submissions", [])
            if subs:
                st.markdown("#### 📥 Uploaded Raw Graphics & Text Suggestions from Client Portal")
                st.dataframe(pd.DataFrame(list(reversed(subs))), use_container_width=True, hide_index=True)

    # ---------------------------------------------------------
    # TAB 6: AI ADVISOR (PM SARAH JENKINS REAL-DATA CHAT)
    # ---------------------------------------------------------
    elif active_tab.startswith("✨"):
        st.markdown("## ✨ AI Advisor — Sarah Jenkins (PM Real-Data Chat)")
        contact = st.selectbox("Speak With:", [f"{e['name']} — {e['role']}" for e in ROSTER], index=7)

        if "boss_chat" not in st.session_state:
            st.session_state.boss_chat = [
                {"role": "assistant", "sender": "Sarah Jenkins (PM)", "content": f"Hey Boss! Currently tracking {len(leads)}/{LEAD_TARGET} Riga leads, {len(pending_drafts)} pending proposals, and {len(clients)} enrolled client(s). What would you like to know?"}
            ]
        for m in st.session_state.boss_chat:
            with st.chat_message(m["role"]):
                st.markdown(f"**{m['sender']}:** {m['content']}")

        qc1, qc2, qc3 = st.columns(3)
        b1 = qc1.button("How many tasks running?")
        b2 = qc2.button("Status of sales team & leads?")
        b3 = qc3.button("Which tasks are blocked?")
        qc4, qc5, qc6 = st.columns(3)
        b4 = qc4.button("How many deliverables today?")
        b5 = qc5.button("Top employee this week?")
        b6 = qc6.button("Assign FAQ task to Copywriter")

        prompt = st.chat_input("Ask Sarah Jenkins from live agency data...")
        if b1: prompt = "How many projects/tasks are currently running?"
        elif b2: prompt = "What is the status of the sales team? How many leads were generated today? Give me the details."
        elif b3: prompt = "Which tasks are blocked, and why?"
        elif b4: prompt = "How many deliverables/posts were published today, and on which platforms?"
        elif b5: prompt = "Which employee completed the most tasks this week?"
        elif b6: prompt = "Assign a new task to Chloe Martin (Copywriter): write 3 AEO FAQ blocks for Neiburgs Hotel, due tomorrow."

        if prompt:
            st.session_state.boss_chat.append({"role": "user", "sender": "Boss", "content": prompt})
            with st.chat_message("user"):
                st.markdown(f"**Boss:** {prompt}")

            pl = prompt.lower()
            total_t = len(df_tasks)
            run_t = int((df_tasks["Status"] == "In Progress").sum()) if total_t else 0
            comp_t = int((df_tasks["Status"] == "Completed").sum()) if total_t else 0
            blk_df = df_tasks[df_tasks["Status"] == "Blocked"] if total_t else pd.DataFrame()

            if "assign" in pl:
                subs = decompose_boss_directive(prompt)
                for t in subs:
                    t["send_email"] = False
                    post_sheet_row(t)
                st.cache_data.clear()
                reply = f"Assigned! Decomposed into **{len(subs)} live tasks** in Google Sheets:\n" + "\n".join([f"- `{t['task_id']}` ➔ **{t['agent_name']}**: {t['task_description']}" for t in subs])
            elif "blocked" in pl:
                if len(blk_df):
                    reply = "🚨 **Blocked Tasks:**\n" + "\n".join([f"- `{r['Task ID']}` ({r['Agent Name']}): {r['Task Description']}" for _, r in blk_df.iterrows()])
                else:
                    reply = "✅ Zero blocked tasks in the live Google Sheet ledger."
            elif "sales" in pl or "lead" in pl:
                recent_l = "\n".join([f"- #{l.get('number')} **{l.get('name')}** (`{l.get('website')}`) — Score **{l.get('aeo_score')}/100**, `{l.get('ready to send')}`" for l in leads[-5:]])
                reply = f"**Sales Team (Jordan Hayes & Maya Lindqvist):**\n- Leads in 17-Col CRM: **{len(leads)} / {LEAD_TARGET}**\n- Pending Proposals: **{len(pending_drafts)}** | Sent: **{len(approved_drafts)}**\n\n**Latest Leads:**\n{recent_l}"
            elif "deliverable" in pl or "post" in pl or "publish" in pl or "platform" in pl:
                reply = f"**Creative & Technical Deliverables:**\n- **{len(leads) * 4}** GitHub AEO files (`schema.json`, `/llms.txt`, `robots_patch.txt`, `cms_snippet.html`)\n- **{len(approved_drafts)}** approved outreach proposals sent\n- **{total_t}** total ledger tasks synced."
            elif "most tasks" in pl or "top employee" in pl:
                counts = df_tasks[df_tasks["Status"] == "Completed"]["Agent Name"].value_counts() if total_t else pd.Series()
                if len(counts):
                    reply = f"🏆 Top performer is **{counts.index[0]}** with **{int(counts.iloc[0])} completed tasks**."
                else:
                    reply = "No completed tasks recorded yet."
            elif "running" in pl or ("how many" in pl and "task" in pl):
                reply = f"Live Google Sheet totals: **{run_t} In Progress**, **{comp_t} Completed**, **{len(blk_df)} Blocked** ({total_t} total tasks)."
            else:
                reply = f"Live Summary (Cycle #{state.get('cycle_count', 0)}): **{len(leads)}** Riga leads audited, **{len(pending_drafts)}** proposals waiting in your queue, **{len(clients)}** enrolled client(s)."

            snd = contact.split(" — ")[0]
            st.session_state.boss_chat.append({"role": "assistant", "sender": snd, "content": reply})
            with st.chat_message("assistant"):
                st.markdown(f"**{snd}:** {reply}")


# =====================================================================
# PORTAL 2: CLIENT DASHBOARD (AEO ENROLLED CLIENT PORTAL)
# =====================================================================
else:
    client_profile = clients[0] if clients else ensure_default_client_profiles()[0]
    cid = client_profile.get("client_id", "CLT-NEIBURGS-01")
    pkg_name = client_profile.get("enrolled_package", "Gold")
    pkg_meta = PACKAGES.get(pkg_name, PACKAGES["Gold"])

    c_top1, c_top2 = st.columns([4, 1])
    with c_top1:
        st.markdown(
            f"<div class='muse-brand'><span class='muse-logo-dot'></span> AEO Vanguard · Client Portal ({client_profile.get('company_name')})</div>",
            unsafe_allow_html=True,
        )
    with c_top2:
        if st.button("🚪 Log Out", key="client_top_logout", use_container_width=True):
            st.session_state.portal_role = None
            st.rerun()

    c_tabs = ["📊 My AEO Dashboard", "⚡ AEO Services Lab", "👋 Welcome & Profile Setup", "💎 My Profile & Package", "📤 Upload Assets & Suggestions"]
    c_active = st.radio("Client Navigation", c_tabs, horizontal=True, label_visibility="collapsed")

    # ---------------------------------------------------------
    # CLIENT TAB 1: MY AEO DASHBOARD
    # ---------------------------------------------------------
    if c_active == "📊 My AEO Dashboard":
        deliv = client_profile.get("deliverables", {})
        subs_cnt = len(client_profile.get("client_submissions", []))

        ch1, ch2, ch3 = st.columns([0.55, 3.3, 1.4])
        with ch1:
            st.markdown("<div class='muse-orb'></div>", unsafe_allow_html=True)
        with ch2:
            st.markdown(
                f"<h2 style='margin:0; font-weight:800;'>Welcome back, {client_profile.get('company_name')} 👋</h2>"
                f"<p style='margin:2px 0 0 0; color:#8E8AA3; font-size:16px;'>Enrolled in <b>{pkg_name} AEO Plan</b> · Managed by {client_profile.get('account_director')}</p>",
                unsafe_allow_html=True,
            )
        with ch3:
            st.markdown(f"<div class='muse-card' style='padding:10px 14px; text-align:center;'><b>Active Tier</b><br><span class='delta-purple'>{pkg_name} (€{pkg_meta['price_eur']}/mo)</span></div>", unsafe_allow_html=True)

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>JSON-LD Schemas Deployed</div><div><span class='muse-kpi-val'>{deliv.get('schemas_deployed', 12)}</span><span class='delta-pos'>/ {pkg_meta['schemas_quota']} quota</span></div><div class='muse-sub'>Built by Alex Rivera (Producer)</div></div>", unsafe_allow_html=True)
        with k2:
            st.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>AEO Content, FAQs & llms.txt</div><div><span class='muse-kpi-val'>{deliv.get('aeo_content_published', 14)}</span><span class='delta-pos'>+4 this week</span></div><div class='muse-sub'>Authored by Chloe Martin (Copywriter)</div></div>", unsafe_allow_html=True)
        with k3:
            st.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>AI Citations & Visual Audits</div><div><span class='muse-kpi-val'>{deliv.get('ai_citations_built', 9)} / {deliv.get('visual_audits_created', 4)}</span><span class='delta-purple'>Live</span></div><div class='muse-sub'>{subs_cnt} Next-Delivery Request(s) Queued</div></div>", unsafe_allow_html=True)
        with k4:
            st.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Share of Model (SoM %)</div><div><span class='muse-kpi-val'>{deliv.get('share_of_model_pct', 38.4)}%</span><span class='delta-pos'>+12.8% MoM</span></div><div class='muse-sub'>ChatGPT · Perplexity · Claude</div></div>", unsafe_allow_html=True)

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
        g1, g2 = st.columns([1.45, 1])
        with g1:
            st.markdown("<div class='muse-card'><b>📈 AI Engine Citation Growth (ChatGPT vs Perplexity)</b>", unsafe_allow_html=True)
            t_df = pd.DataFrame(deliv.get("monthly_trend", [{"Month": "Oct", "ChatGPT SoM %": 29, "Perplexity SoM %": 33}, {"Month": "Nov", "ChatGPT SoM %": 35.2, "Perplexity SoM %": 41.6}]))
            t_melt = t_df.melt("Month", var_name="Engine", value_name="SoM %")
            ch = alt.Chart(t_melt).mark_line(point=True, strokeWidth=3).encode(
                x=alt.X("Month:N", sort=None, title=None),
                y=alt.Y("SoM %:Q", title=None),
                color=alt.Color("Engine:N", scale=alt.Scale(range=["#6342FF", "#2563EB"])),
                tooltip=["Month", "Engine", "SoM %"],
            ).properties(height=240)
            st.altair_chart(ch, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with g2:
            st.markdown("<div class='muse-card'><b>🍩 Monthly Package Quota Utilization</b>", unsafe_allow_html=True)
            q_df = pd.DataFrame({
                "Deliverable": ["JSON-LD Schemas", "AEO Content & FAQs", "AI Citations"],
                "Delivered": [deliv.get("schemas_deployed", 12), deliv.get("aeo_content_published", 14), deliv.get("ai_citations_built", 9)],
            })
            dch = alt.Chart(q_df).mark_arc(innerRadius=52, outerRadius=90).encode(
                theta="Delivered:Q",
                color=alt.Color("Deliverable:N", scale=alt.Scale(range=["#6342FF", "#2563EB", "#A78BFA"])),
                tooltip=["Deliverable", "Delivered"],
            ).properties(height=240)
            st.altair_chart(dch, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='muse-card'><b>📦 Live Delivered AEO Artifacts for Your Domain</b>", unsafe_allow_html=True)
        st.markdown(
            f"- [📐 Validated LocalBusiness + FAQPage Schema (JSON-LD)](https://github.com/ArdaTkn/aeo-agency/blob/main/schema/neiburgs_hotel_restaurant_schema.json)\n"
            f"- [🧠 Machine-Readable /llms.txt Entity File](https://github.com/ArdaTkn/aeo-agency/blob/main/specs/neiburgs_hotel_restaurant_llms.txt)\n"
            f"- [🛠️ AI-Crawler robots.txt Allow Patch](https://github.com/ArdaTkn/aeo-agency/blob/main/audits/neiburgs_hotel_restaurant_robots_patch.txt)\n"
            f"- [🔌 Drop-In CMS Header Snippet](https://github.com/ArdaTkn/aeo-agency/blob/main/specs/neiburgs_hotel_restaurant_cms_snippet.html)"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # CLIENT TAB 1.5: AEO SERVICES LAB (5 CORE AEO SERVICES)
    # ---------------------------------------------------------
    elif c_active == "⚡ AEO Services Lab":
        render_aeo_services_studio(leads, clients, post_sheet_row, default_brand=client_profile.get("company_name"), portal_mode="client")

    # ---------------------------------------------------------
    # CLIENT TAB 2: WELCOME & PROFILE SETUP
    # ---------------------------------------------------------
    elif c_active == "👋 Welcome & Profile Setup":
        st.markdown("## 👋 Welcome! Configure Your AEO Brand Profile")
        st.markdown("Complete your onboarding setup below. **Elena Rostova (Account Director)** automatically routes these parameters to our Strategy & Creative Production team.")

        with st.form("client_profile_setup"):
            c1, c2 = st.columns(2)
            comp_name = c1.text_input("Company / Brand Name", value=client_profile.get("company_name", ""))
            web_url = c2.text_input("Website URL", value=client_profile.get("website", ""))
            city_mkt = c1.text_input("Target City / Market", value=client_profile.get("city_market", ""))
            ind = c2.text_input("Industry / Niche", value=client_profile.get("industry", ""))
            cms = c1.selectbox("CMS / Website Stack", ["Custom / WordPress", "Webflow", "Shopify", "Next.js / React"], index=0)
            voice = c2.text_input("Brand Voice & Tone", value=client_profile.get("brand_voice", ""))
            queries_txt = st.text_area("Priority ChatGPT / Perplexity Questions to Rank #1 For (one per line)", value="\n".join(client_profile.get("target_ai_queries", [])))
            comps_txt = st.text_input("Top Competitors (comma separated)", value=", ".join(client_profile.get("competitors", [])))

            if st.form_submit_button("💾 Save Onboarding Profile & Sync with Agency →", type="primary", use_container_width=True):
                patch = {
                    "company_name": comp_name,
                    "website": web_url,
                    "city_market": city_mkt,
                    "industry": ind,
                    "cms_platform": cms,
                    "brand_voice": voice,
                    "target_ai_queries": [q.strip() for q in queries_txt.splitlines() if q.strip()],
                    "competitors": [x.strip() for x in comps_txt.split(",") if x.strip()],
                }
                post_sheet_row({
                    "task_id": f"CLIENT-PROFILE-{cid}",
                    "assigned_by": f"Client ({comp_name})",
                    "agent_name": "Elena Rostova (Agent 3: Account Director)",
                    "task_description": json.dumps(patch),
                    "priority": "High",
                    "status": "Completed",
                    "output_link": SHEET_PUBLIC_URL,
                    "completion_time": "Instant",
                    "send_email": False,
                })
                st.session_state.local_client_profile_patch[cid] = patch
                st.cache_data.clear()
                st.success("✓ Onboarding Profile saved and synced with Elena Rostova (Account Director)!")

    # ---------------------------------------------------------
    # CLIENT TAB 3: MY PROFILE & PACKAGE (SILVER / GOLD / PLATINUM)
    # ---------------------------------------------------------
    elif c_active == "💎 My Profile & Package":
        st.markdown("## 💎 My Profile & Enrolled AEO Package")
        st.markdown(
            f"""
            <div class="muse-card">
                <h3 style="margin:0;">🏢 {client_profile.get('company_name')} — Enrolled in <span class="delta-purple">{pkg_name} AEO Package</span></h3>
                <p style="color:#6E6B82; margin-top:6px;">
                    <b>Website:</b> {client_profile.get('website')} | <b>Dedicated Account Director:</b> {client_profile.get('account_director')} | <b>Monthly Plan:</b> €{pkg_meta['price_eur']}/mo
                </p>
                <p style="margin:4px 0;"><b>Included Deliverables:</b> {pkg_meta['summary']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### 📦 Compare Silver · Gold · Platinum AEO Plans")
        pcols = st.columns(3)
        icons = {"Silver": "🥈", "Gold": "🥇", "Platinum": "💎"}
        for idx, (pname, pinfo) in enumerate(PACKAGES.items()):
            is_cur = pname == pkg_name
            with pcols[idx]:
                st.markdown(
                    f"""
                    <div class="agent-card" style="border: {'2px solid #6342FF' if is_cur else '1px solid #ECEAF4'};">
                        <h3 style="margin:0;">{icons[pname]} {pname} AEO {'(Current)' if is_cur else ''}</h3>
                        <h2 style="color:#6342FF; margin:6px 0;">€{pinfo['price_eur']:,}<span style="font-size:13px; color:#8E8AA3;">/mo</span></h2>
                        <p style="font-size:13px; color:#1F1D2B;">{pinfo['summary']}</p>
                        <ul style="font-size:12px; color:#6E6B82; padding-left:18px;">
                            <li>{pinfo['monthly_prompts']} LLM prompt audits/mo</li>
                            <li>{pinfo['schemas_quota']} JSON-LD schemas/mo</li>
                            <li>{pinfo['content_quota']} AEO content & FAQ assets/mo</li>
                            <li>{pinfo['citations_quota']} authority citations/mo</li>
                        </ul>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if not is_cur:
                    if st.button(f"Switch / Upgrade to {pname}", key=f"upg_{pname}", use_container_width=True):
                        post_sheet_row({
                            "task_id": f"TSK-BIZDEV-{int(time.time())}",
                            "assigned_by": f"Client ({client_profile.get('company_name')})",
                            "agent_name": "Marcus Vance (Agent 4: Business Dev Manager)",
                            "task_description": f"Client requested package change from {pkg_name} to {pname} (€{pinfo['price_eur']}/mo).",
                            "priority": "High",
                            "status": "In Progress",
                            "output_link": SHEET_PUBLIC_URL,
                            "completion_time": "Pending BizDev",
                            "send_email": True,
                            "report_date": f"Client Upgrade Request: {pname}",
                        })
                        st.cache_data.clear()
                        st.success(f"✓ Upgrade request to {pname} sent to Marcus Vance (Business Dev Manager)!")

    # ---------------------------------------------------------
    # CLIENT TAB 4: UPLOAD RAW GRAPHICS & TEXT SUGGESTIONS
    # ---------------------------------------------------------
    elif c_active == "📤 Upload Assets & Suggestions":
        st.markdown("## 📤 Upload Raw Graphics & Suggestions for Next Delivery")
        st.markdown("Share raw photos, brand brochures, menus, or text suggestions. **Elena Rostova (Account Director)** routes them directly to Copywriter **Chloe Martin** and Producer **Alex Rivera**.")

        with st.form("client_upload_form"):
            target_type = st.selectbox(
                "Target AEO Deliverable Type",
                ["FAQ & Comparison Copy", "JSON-LD Schema Update", "/llms.txt Knowledge Update", "Reddit / Authority Citation Campaign", "Visual AEO Audit Graphic"],
            )
            suggestion = st.text_area(
                "Text Suggestion / Instructions for Next Delivery",
                placeholder="e.g. Please feature our new 2026 Riga Art Nouveau private dining suite in ChatGPT FAQ schemas and attach our raw menu graphics...",
                height=130,
            )
            uploaded_files = st.file_uploader(
                "Upload Raw Graphics or Reference Docs (PNG, JPG, PDF, DOCX, TXT)",
                type=["png", "jpg", "jpeg", "pdf", "docx", "txt", "md"],
                accept_multiple_files=True,
            )

            if st.form_submit_button("🚀 Submit to Agency Production Team →", type="primary", use_container_width=True):
                if not suggestion.strip() and not uploaded_files:
                    st.error("Please upload at least one file or enter a text suggestion.")
                else:
                    file_names = [f.name for f in uploaded_files] if uploaded_files else []
                    req_id = f"CLIENT-REQ-{int(time.time())}"
                    req_obj = {
                        "req_id": req_id,
                        "client_id": cid,
                        "submitted_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                        "target_deliverable": target_type,
                        "suggestion_text": suggestion.strip(),
                        "uploaded_files": file_names or ["Text suggestion only"],
                        "assigned_to": "Elena Rostova -> Chloe Martin & Alex Rivera",
                        "status": "Queued for Next Delivery",
                    }
                    post_sheet_row({
                        "task_id": req_id,
                        "assigned_by": f"Client ({client_profile.get('company_name')})",
                        "agent_name": "Elena Rostova (Agent 3: Account Director)",
                        "task_description": json.dumps(req_obj),
                        "priority": "High",
                        "status": "In Progress",
                        "output_link": SHEET_PUBLIC_URL,
                        "completion_time": "Queued",
                        "send_email": False,
                    })
                    post_sheet_row({
                        "task_id": f"TSK-ACCT-{int(time.time())}",
                        "assigned_by": f"Client ({client_profile.get('company_name')})",
                        "agent_name": "Elena Rostova (Agent 3: Account Director)",
                        "task_description": f"New Client Asset/Suggestion ({target_type}): '{suggestion.strip()[:90]}' | Files: {', '.join(req_obj['uploaded_files'])}",
                        "priority": "High",
                        "status": "In Progress",
                        "output_link": SHEET_PUBLIC_URL,
                        "completion_time": "Active",
                        "send_email": False,
                    })
                    st.session_state.local_client_reqs.append(req_obj)
                    st.cache_data.clear()
                    st.success("✓ Submitted! Your files & suggestions are now visible in the Boss Dashboard and queued for next delivery.")
                    if uploaded_files:
                        for uf in uploaded_files:
                            if uf.type.startswith("image/"):
                                st.image(uf, caption=f"Uploaded Raw Asset: {uf.name}", width=260)

        st.markdown("### 🗂️ Your Submitted Requests & Delivery Queue")
        subs = client_profile.get("client_submissions", [])
        if subs:
            st.dataframe(pd.DataFrame(list(reversed(subs))), use_container_width=True, hide_index=True)
        else:
            st.info("No submissions yet.")
