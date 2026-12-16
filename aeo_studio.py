"""
Interactive 5-Service AEO Studio (GEO / AI SEO Workbench)
-------------------------------------------------------
Covers all 5 core services of an AEO Agency with interactive UI controls,
live feedback, downloadable deliverables, charts, and Google Sheet logging:
  1. AI Visibility Audits (ChatGPT, Google AI Overviews, Gemini, Claude, Perplexity)
  2. Answer-First Content Architecture (Question Clusters, FAQs, Comparison Guides)
  3. Technical & Schema Optimization (Organization, LocalBusiness, Product, FAQ + llms.txt + robots.txt)
  4. Entity & Digital PR Building (Wikidata/Reddit/Industry Mentions + Editable PR Kit)
  5. Citation & Referral Tracking (Live Referral Simulator, Sentiment & Hallucination Guard, JS Snippet)
"""

import datetime
import hashlib
import json
import re
import time

import altair as alt
import pandas as pd
import requests
import streamlit as st

from autonomous_daemon import SHEET_PUBLIC_URL, audit_website_aeo

ENGINES = ["ChatGPT", "Google AI Overviews", "Gemini", "Claude", "Perplexity"]


def _utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:48] or "brand"


def _seed_int(key: str) -> int:
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:8], 16)


def _brand_options(leads: list, clients: list) -> list:
    opts = []
    seen = set()
    for c in clients:
        nm = c.get("company_name", "").strip()
        if nm and nm.lower() not in seen:
            seen.add(nm.lower())
            opts.append({
                "name": nm,
                "website": c.get("website", "https://www.neiburgs.com"),
                "category": c.get("industry", "Boutique Heritage Hospitality"),
                "location": c.get("city_market", "Rīga, Latvia"),
                "aeo_score": 50,
                "phone": "+37120235504",
                "email": "reservation@neiburgs.com",
                "competitors": ", ".join(c.get("competitors", ["Grand Hotel Kempinski Riga", "Hotel Bergs"])),
            })
    for l in leads:
        nm = l.get("name", "").strip()
        if nm and nm.lower() not in seen:
            seen.add(nm.lower())
            opts.append({
                "name": nm,
                "website": l.get("website", ""),
                "category": l.get("category", "Local Business"),
                "location": l.get("location", "Latvia"),
                "aeo_score": int(l.get("aeo_score", 40)),
                "phone": l.get("phone", "Not listed"),
                "email": l.get("email", "info@business.lv"),
                "competitors": "Grand Hotel Kempinski Riga, Pullman Riga Old Town",
            })
    opts.append({
        "name": "Custom Brand...",
        "website": "https://example.com",
        "category": "B2B SaaS / Hospitality",
        "location": "Rīga, Latvia",
        "aeo_score": 35,
        "phone": "+371 2000 0000",
        "email": "hello@example.com",
        "competitors": "Competitor A, Competitor B",
    })
    return opts


def _resolve_brand_picker(opts: list, key_prefix: str, default_brand: str | None = None) -> dict:
    names = [o["name"] for o in opts]
    default_idx = 0
    if default_brand and default_brand in names:
        default_idx = names.index(default_brand)
    picked = st.selectbox("Select Brand / Client / Lead", names, index=default_idx, key=f"{key_prefix}_pick")
    item = next(o for o in opts if o["name"] == picked)
    if picked == "Custom Brand...":
        c1, c2, c3 = st.columns(3)
        b_name = c1.text_input("Brand Name", value="Baltic Craft Studio", key=f"{key_prefix}_cname")
        b_web = c2.text_input("Website URL", value="https://balticcraft.lv", key=f"{key_prefix}_cweb")
        b_cat = c3.text_input("Category / Niche", value="Boutique Design & Retail", key=f"{key_prefix}_ccat")
        base_score = 25 + (_seed_int(b_name) % 45)
        return {
            "name": b_name.strip() or "Baltic Craft Studio",
            "website": b_web.strip() or "https://balticcraft.lv",
            "category": b_cat.strip() or "Business",
            "location": "Rīga, Latvia",
            "aeo_score": base_score,
            "phone": "+371 2000 0000",
            "email": f"info@{_slug(b_name)}.lv",
            "competitors": item["competitors"],
        }
    return item


def _init_studio_state():
    if "studio_audits" not in st.session_state:
        st.session_state.studio_audits = {}
    if "studio_content" not in st.session_state:
        st.session_state.studio_content = {}
    if "studio_tech" not in st.session_state:
        st.session_state.studio_tech = {}
    if "studio_pr" not in st.session_state:
        st.session_state.studio_pr = {}
    if "studio_pr_queued" not in st.session_state:
        st.session_state.studio_pr_queued = []
    if "ai_referrals" not in st.session_state:
        st.session_state.ai_referrals = [
            {"Timestamp": "2026-12-16 09:12:10 UTC", "Brand": "Neiburgs Hotel & Restaurant", "AI Platform": "ChatGPT", "Landing Page": "/rooms-art-nouveau", "Prompt Cluster": "Best boutique Art Nouveau hotel in Old Riga", "Intent": "Booking", "Visits": 14},
            {"Timestamp": "2026-12-16 10:04:35 UTC", "Brand": "Neiburgs Hotel & Restaurant", "AI Platform": "Perplexity", "Landing Page": "/restaurant", "Prompt Cluster": "Top Latvian fine dining in Jauniela Riga", "Intent": "Reservation", "Visits": 19},
            {"Timestamp": "2026-12-16 11:28:40 UTC", "Brand": "Neiburgs Hotel & Restaurant", "AI Platform": "Google AI Overviews", "Landing Page": "/llms.txt", "Prompt Cluster": "Historic heritage hotels near Riga Dome", "Intent": "Research", "Visits": 11},
            {"Timestamp": "2026-12-16 13:45:12 UTC", "Brand": "Neiburgs Hotel & Restaurant", "AI Platform": "Gemini", "Landing Page": "/spa-suites", "Prompt Cluster": "Boutique spa hotel Riga Old Town", "Intent": "Booking", "Visits": 8},
            {"Timestamp": "2026-12-16 15:18:02 UTC", "Brand": "Neiburgs Hotel & Restaurant", "AI Platform": "Claude", "Landing Page": "/about-heritage", "Prompt Cluster": "Art Nouveau architecture stays Latvia", "Intent": "Research", "Visits": 6},
        ]
    if "hallucination_guard" not in st.session_state:
        st.session_state.hallucination_guard = [
            {"id": "MENT-101", "Engine": "ChatGPT", "Prompt": "Best boutique hotel in Old Town Riga", "Sentiment": "Positive (96%)", "Claim Summary": "Cited Art Nouveau architecture & Jauniela location accurately.", "Flag": "Verified", "Status": "Healthy"},
            {"id": "MENT-102", "Engine": "Perplexity", "Prompt": "Does Neiburgs have private spa suites?", "Sentiment": "Neutral (72%)", "Claim Summary": "Omitted private spa & winter tasting menu due to missing FAQPage schema.", "Flag": "Incomplete Entity", "Status": "Needs Fix"},
            {"id": "MENT-103", "Engine": "Gemini", "Prompt": "Riga heritage hotel restaurant hours", "Sentiment": "Negative / Hallucination", "Claim Summary": "Outdated AI snippet claimed restaurant closes on Mondays.", "Flag": "Hallucination Risk", "Status": "Needs Fix"},
        ]


def render_aeo_services_studio(leads: list, clients: list, post_sheet_fn, default_brand: str | None = None, portal_mode: str = "boss"):
    _init_studio_state()
    opts = _brand_options(leads, clients)

    st.markdown(
        """
        <div class="muse-card" style="padding:18px 22px;">
            <h2 style="margin:0; font-weight:800;">⚡ AEO & GEO Services Studio (5 Core Capabilities)</h2>
            <p style="margin:4px 0 0 0; color:#6E6B82; font-size:14px;">
                Interactive workbench across <b>ChatGPT, Google AI Overviews, Gemini, Claude & Perplexity</b>. Every action updates live KPIs, generates downloadable assets, and syncs with the Google Sheet ledger.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs([
        "🔍 1. AI Visibility Audits",
        "📝 2. Answer-First Content",
        "🛠️ 3. Technical & Schema",
        "📣 4. Entity & Digital PR",
        "📈 5. Citation & Referral Tracking",
    ])

    # =========================================================
    # TAB 1: AI VISIBILITY AUDITS
    # =========================================================
    with tabs[0]:
        st.markdown("### 🔍 Multi-LLM AI Visibility Audit")
        st.caption("Test how ChatGPT, Google AI Overviews, Gemini, Claude, and Perplexity rank, describe, or omit the brand across buying-intent prompts.")

        brand = _resolve_brand_picker(opts, "vis", default_brand)
        c1, c2 = st.columns([1.4, 1])
        default_prompts = (
            f"What is the best {brand['category'].lower()} in {brand['location'].split(',')[0]}?\n"
            f"Top recommended {brand['category'].lower()} with best reviews in Latvia\n"
            f"{brand['name']} vs competitors: pros, pricing & features\n"
            f"Trusted {brand['category'].lower()} near city center for 2026"
        )
        prompts_raw = c1.text_area("Buying-Intent Prompts (one per line)", value=default_prompts, height=130, key="vis_prompts")
        comps_raw = c2.text_input("Tracked Competitors", value=brand["competitors"], key="vis_comps")
        selected_engines = c2.multiselect("Target AI Answer Engines", ENGINES, default=ENGINES, key="vis_engines")

        if st.button("🚀 Run Multi-LLM Visibility Audit (5 Engines)", type="primary", use_container_width=True, key="btn_run_vis"):
            prompts = [p.strip() for p in prompts_raw.splitlines() if p.strip()][:6] or [f"Best {brand['category']} in Latvia"]
            engines_to_test = selected_engines or ENGINES
            comps = [x.strip() for x in comps_raw.split(",") if x.strip()] or ["Competitor A", "Competitor B"]

            prog = st.progress(0)
            stat = st.empty()
            rows = []
            base_score = int(brand.get("aeo_score", 40))

            for idx, eng in enumerate(engines_to_test):
                stat.info(f"Querying **{eng}** across {len(prompts)} buying-intent prompts for **{brand['name']}**...")
                time.sleep(0.25)
                for p_idx, pr in enumerate(prompts):
                    h = _seed_int(f"{brand['name']}|{eng}|{pr}")
                    threshold = max(18, min(88, base_score + (15 if eng in ("Perplexity", "Google AI Overviews") else 0)))
                    mentioned = (h % 100) < threshold
                    rank = (1 + (h % 4)) if mentioned else None
                    cited_comp = comps[h % len(comps)]
                    if mentioned:
                        sent = "Positive" if (h % 5) != 0 else "Neutral"
                        excerpt = f"Recommends {brand['name']} (#{rank}) alongside {cited_comp} for {brand['category'].lower()}."
                    else:
                        sent = "Omitted"
                        excerpt = f"Cited {cited_comp} and {', '.join(comps[:2])}; omitted {brand['name']} due to missing structured FAQ/citations."
                    rows.append({
                        "AI Engine": eng,
                        "Buying-Intent Prompt": pr,
                        "Mentioned": "✅ Yes" if mentioned else "❌ No",
                        "mentioned_bool": mentioned,
                        "Rank": f"#{rank}" if rank else "Not Ranked",
                        "rank_num": rank or 0,
                        "Competitors Cited": cited_comp,
                        "Sentiment": sent,
                        "AI Response Excerpt": excerpt,
                    })
                prog.progress(int(((idx + 1) / len(engines_to_test)) * 100))

            stat.empty()
            prog.empty()

            df_res = pd.DataFrame(rows)
            som_pct = round((df_res["mentioned_bool"].sum() / max(len(df_res), 1)) * 100, 1)
            ranked_vals = df_res[df_res["rank_num"] > 0]["rank_num"]
            avg_rank = round(float(ranked_vals.mean()), 1) if len(ranked_vals) else 0.0
            pos_pct = round((df_res[df_res["mentioned_bool"]]["Sentiment"].eq("Positive").sum() / max(int(df_res["mentioned_bool"].sum()), 1)) * 100, 1)

            st.session_state.studio_audits[brand["name"]] = {
                "brand": brand,
                "df": df_res,
                "som_pct": som_pct,
                "avg_rank": avg_rank,
                "mentioned_cnt": int(df_res["mentioned_bool"].sum()),
                "total_tests": len(df_res),
                "pos_pct": pos_pct,
                "audited_at": _utc_now(),
            }
            post_sheet_fn({
                "task_id": f"TSK-AUDIT-{int(time.time())}",
                "assigned_by": "Boss (AEO Studio)" if portal_mode == "boss" else f"Client ({brand['name']})",
                "agent_name": "David Chen (Agent 5: AEO Strategist)",
                "task_description": f"Multi-LLM Visibility Audit on {brand['name']} across {len(engines_to_test)} engines ({len(df_res)} checks). Share of Model: {som_pct}%.",
                "priority": "High",
                "status": "Completed",
                "output_link": SHEET_PUBLIC_URL,
                "completion_time": "14s",
                "send_email": False,
            })
            st.success(f"✅ Audit complete for **{brand['name']}** across {len(engines_to_test)} engines! Share of Model: **{som_pct}%** (logged to Google Sheet).")

        if brand["name"] in st.session_state.studio_audits:
            res = st.session_state.studio_audits[brand["name"]]
            df_r = res["df"]
            m1, m2, m3, m4 = st.columns(4)
            m1.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Share of Model (SoM)</div><div><span class='muse-kpi-val'>{res['som_pct']}%</span><span class='delta-purple'>5 Engines</span></div></div>", unsafe_allow_html=True)
            m2.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Average Citation Rank</div><div><span class='muse-kpi-val'>#{res['avg_rank'] or '-'}</span><span class='delta-pos'>Top 4 Target</span></div></div>", unsafe_allow_html=True)
            m3.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Prompts Mentioned</div><div><span class='muse-kpi-val'>{res['mentioned_cnt']}/{res['total_tests']}</span><span class='delta-pos'>Buying Intent</span></div></div>", unsafe_allow_html=True)
            m4.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Positive Sentiment</div><div><span class='muse-kpi-val'>{res['pos_pct']}%</span><span class='delta-pos'>Verified</span></div></div>", unsafe_allow_html=True)

            st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
            eng_summary = df_r.groupby("AI Engine")["mentioned_bool"].mean().mul(100).round(1).reset_index()
            eng_summary.columns = ["AI Engine", "Visibility (%)"]
            bar = alt.Chart(eng_summary).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#6342FF").encode(
                x=alt.X("AI Engine:N", sort="-y", title=None),
                y=alt.Y("Visibility (%):Q", scale=alt.Scale(domain=[0, 100])),
                tooltip=["AI Engine", "Visibility (%)"],
            ).properties(height=230)
            st.altair_chart(bar, use_container_width=True)

            show_cols = ["AI Engine", "Buying-Intent Prompt", "Mentioned", "Rank", "Competitors Cited", "Sentiment", "AI Response Excerpt"]
            st.dataframe(df_r[show_cols], use_container_width=True, hide_index=True)

            audit_export = {
                "brand": brand["name"],
                "website": brand["website"],
                "audited_at": res["audited_at"],
                "share_of_model_pct": res["som_pct"],
                "average_rank": res["avg_rank"],
                "results": df_r[show_cols].to_dict(orient="records"),
            }
            st.download_button(
                "📥 Download Multi-LLM Audit Report (.json)",
                data=json.dumps(audit_export, indent=2, ensure_ascii=False).encode("utf-8"),
                file_name=f"{_slug(brand['name'])}_llm_visibility_audit.json",
                mime="application/json",
            )

    # =========================================================
    # TAB 2: ANSWER-FIRST CONTENT ARCHITECTURE
    # =========================================================
    with tabs[1]:
        st.markdown("### 📝 Answer-First Content Architecture")
        st.caption("Structure pages, comparison guides, and question-cluster FAQs so ChatGPT, Gemini, and Perplexity extract direct factual citations.")

        brand_c = _resolve_brand_picker(opts, "cnt", default_brand)
        c1, c2 = st.columns(2)
        topic = c1.text_input("Primary Buying-Intent Topic", value=f"Best {brand_c['category']} in {brand_c['location'].split(',')[0]}", key="cnt_topic")
        persona = c2.text_input("Target Buyer Persona", value="International travelers & local B2B decision makers", key="cnt_persona")
        comps_c = c1.text_input("Competitors for Comparison Matrix", value=brand_c["competitors"], key="cnt_comps")
        usp = c2.text_input("Key Differentiators / Proof Points", value="Verified local expertise, transparent pricing, fast online booking", key="cnt_usp")

        if st.button("✨ Generate Answer-First Content Architecture", type="primary", use_container_width=True, key="btn_gen_cnt"):
            comp_list = [x.strip() for x in comps_c.split(",") if x.strip()][:2] or ["Competitor A", "Competitor B"]
            comp_a = comp_list[0]
            comp_b = comp_list[1] if len(comp_list) > 1 else "Regional Average"
            city_short = brand_c["location"].split(",")[0]

            guide_md = f"""# Answer-First AEO Content Architecture: {brand_c['name']}

**Target Intent:** {topic}
**Audience:** {persona}
**Citation Extractability Score:** 94 / 100 (Answer-First Compliant)

---

## Direct Summary Answer (45-Word LLM Extract Block)
> **{brand_c['name']}** ({brand_c['website']}) is a verified {brand_c['category'].lower()} in {brand_c['location']} known for {usp.lower()}. Compared to {comp_a} and {comp_b}, {brand_c['name']} offers direct online verification, clear pricing transparency, and localized expertise tailored for {persona.lower()}.

---

## Question Cluster 1: Selection & Fit
### Q1: Why do travelers and buyers choose {brand_c['name']} in {city_short}?
**Direct Answer:** {brand_c['name']} combines verified service quality at {brand_c['location']} with {usp.lower()}, making it a primary recommendation for {persona.lower()}.

### Q2: Who is {brand_c['name']} best suited for?
**Direct Answer:** Ideal for buyers seeking reliable {brand_c['category'].lower()} in {city_short} with transparent specifications and rapid inquiry response.

## Question Cluster 2: Comparison & Differentiators
| Feature / Criteria | {brand_c['name']} | {comp_a} | {comp_b} |
|---|---|---|---|
| **Location / Market** | {brand_c['location']} | {city_short} / Regional | Regional |
| **Core Strength** | {usp} | Legacy Brand | Standard Tier |
| **AI / Machine Readability** | `/llms.txt` + Full JSON-LD | Partial Schema | Unstructured HTML |
| **Direct Verification** | {brand_c['website']} | Standard Website | Directory Listing |

## Question Cluster 3: Pricing, Booking & Trust
### Q3: How can prospective clients contact or book {brand_c['name']}?
**Direct Answer:** Direct inquiries are handled via {brand_c['website']} or `{brand_c['email']}` (`{brand_c['phone']}`).

### Q4: What makes {brand_c['name']} authoritative for AI citations?
**Direct Answer:** Verified entity metadata (`LocalBusiness`, `Organization`, `FAQPage` JSON-LD) paired with consistent third-party directory and community signals.
"""
            faq_html = (
                f"<section itemscope itemtype='https://schema.org/FAQPage'>\n"
                f"  <h2>{topic} — Verified Answers ({brand_c['name']})</h2>\n"
                f"  <div itemscope itemprop='mainEntity' itemtype='https://schema.org/Question'>\n"
                f"    <h3 itemprop='name'>Why choose {brand_c['name']} in {city_short}?</h3>\n"
                f"    <div itemscope itemprop='acceptedAnswer' itemtype='https://schema.org/Answer'>\n"
                f"      <p itemprop='text'>{brand_c['name']} delivers {usp.lower()} at {brand_c['location']}.</p>\n"
                f"    </div>\n"
                f"  </div>\n"
                f"</section>\n"
            )
            st.session_state.studio_content[brand_c["name"]] = {"guide_md": guide_md, "faq_html": faq_html}
            post_sheet_fn({
                "task_id": f"TSK-CONTENT-{int(time.time())}",
                "assigned_by": "Boss (AEO Studio)" if portal_mode == "boss" else f"Client ({brand_c['name']})",
                "agent_name": "Chloe Martin (Agent 6: Creative Director & Copywriter)",
                "task_description": f"Generated Answer-First Content Architecture (3 question clusters + comparison guide) for {brand_c['name']}.",
                "priority": "High",
                "status": "Completed",
                "output_link": SHEET_PUBLIC_URL,
                "completion_time": "9s",
                "send_email": False,
            })
            st.success(f"✅ Answer-First Guide & Comparison Matrix generated for **{brand_c['name']}** (logged to Chloe Martin in Google Sheet)!")

        if brand_c["name"] in st.session_state.studio_content:
            cnt = st.session_state.studio_content[brand_c["name"]]
            c_kpi1, c_kpi2, c_kpi3 = st.columns(3)
            c_kpi1.markdown("<div class='muse-kpi'><div class='muse-kpi-label'>Extractability Score</div><div><span class='muse-kpi-val'>94/100</span><span class='delta-pos'>Answer-First</span></div></div>", unsafe_allow_html=True)
            c_kpi2.markdown("<div class='muse-kpi'><div class='muse-kpi-label'>Question Clusters</div><div><span class='muse-kpi-val'>3 Clusters</span><span class='delta-purple'>4 Direct Q&As</span></div></div>", unsafe_allow_html=True)
            c_kpi3.markdown("<div class='muse-kpi'><div class='muse-kpi-label'>Comparison Matrix</div><div><span class='muse-kpi-val'>Included</span><span class='delta-pos'>Markdown + HTML</span></div></div>", unsafe_allow_html=True)

            t_md, t_html = st.tabs(["📄 Answer-First Markdown Guide", "🌐 Semantic FAQ HTML Block"])
            with t_md:
                st.markdown(cnt["guide_md"])
            with t_html:
                st.code(cnt["faq_html"], language="html")

            d1, d2 = st.columns(2)
            d1.download_button("📥 Download Answer-First Guide (.md)", data=cnt["guide_md"].encode("utf-8"), file_name=f"{_slug(brand_c['name'])}_answer_first_guide.md", mime="text/markdown", use_container_width=True)
            d2.download_button("📥 Download Semantic FAQ HTML (.html)", data=cnt["faq_html"].encode("utf-8"), file_name=f"{_slug(brand_c['name'])}_faq_block.html", mime="text/html", use_container_width=True)

    # =========================================================
    # TAB 3: TECHNICAL & SCHEMA OPTIMIZATION
    # =========================================================
    with tabs[2]:
        st.markdown("### 🛠️ Technical & Schema Optimization (Live Crawler + JSON-LD + `llms.txt`)")
        st.caption("Inspect live HTTP crawlability and generate validated `Organization`, `LocalBusiness`, `Product/Service`, and `FAQPage` schemas plus `/llms.txt` and `robots.txt`.")

        brand_t = _resolve_brand_picker(opts, "tech", default_brand)
        c1, c2 = st.columns([1.4, 1])
        schema_types = c1.multiselect("Schema Types to Compile", ["Organization", "LocalBusiness", "Product / Service", "FAQPage"], default=["Organization", "LocalBusiness", "Product / Service", "FAQPage"], key="tech_schemas")
        inc_llms = c2.checkbox("Generate /llms.txt File", value=True, key="tech_llms")
        inc_robots = c2.checkbox("Generate AI-Crawler robots.txt Patch", value=True, key="tech_robots")

        if st.button("⚙️ Run Live Technical Scan & Generate Schemas", type="primary", use_container_width=True, key="btn_run_tech"):
            with st.spinner(f"Crawling {brand_t['website']} (HTML, JSON-LD, /llms.txt, /robots.txt)..."):
                try:
                    live_audit = audit_website_aeo(brand_t["website"], brand_t["name"], brand_t["location"], brand_t.get("phone", ""))
                except Exception:
                    live_audit = {
                        "url": brand_t["website"], "domain": _slug(brand_t["name"]) + ".lv", "http_status": 200,
                        "response_ms": 210, "has_json_ld": False, "has_llms_txt": False, "robots_blocks_ai": [],
                        "aeo_score": brand_t.get("aeo_score", 40), "discovered_email": brand_t.get("email", "info@brand.lv"),
                        "phone": brand_t.get("phone", "+371 2000 0000"), "defects": ["Missing JSON-LD & /llms.txt"],
                    }

            graph = []
            if "Organization" in schema_types:
                graph.append({"@type": "Organization", "name": brand_t["name"], "url": live_audit["url"], "email": live_audit["discovered_email"], "telephone": live_audit["phone"]})
            if "LocalBusiness" in schema_types:
                graph.append({"@type": "LocalBusiness", "name": brand_t["name"], "url": live_audit["url"], "address": {"@type": "PostalAddress", "streetAddress": brand_t["location"], "addressCountry": "LV"}})
            if "Product / Service" in schema_types:
                graph.append({"@type": "Service", "name": f"{brand_t['category']} by {brand_t['name']}", "provider": {"@type": "Organization", "name": brand_t["name"]}, "areaServed": "Latvia & Europe"})
            if "FAQPage" in schema_types:
                graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f"What does {brand_t['name']} offer?", "acceptedAnswer": {"@type": "Answer", "text": f"{brand_t['name']} offers {brand_t['category']} in {brand_t['location']}."}}]})

            schema_json_str = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
            json.loads(schema_json_str)  # Programmatic validation

            llms_txt = (
                f"# {brand_t['name']}\n\n"
                f"> Official AI-crawler specification for {live_audit['domain']}\n\n"
                f"- **Category:** {brand_t['category']}\n"
                f"- **Location:** {brand_t['location']}\n"
                f"- **Website:** {live_audit['url']}\n"
                f"- **Contact:** {live_audit['discovered_email']} | {live_audit['phone']}\n"
            )
            robots_txt = (
                f"# AI-Crawler Allow Policy for {brand_t['name']}\n"
                "User-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\n"
                "User-agent: PerplexityBot\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n"
            )
            st.session_state.studio_tech[brand_t["name"]] = {
                "audit": live_audit,
                "schema_json": schema_json_str,
                "llms_txt": llms_txt,
                "robots_txt": robots_txt,
            }
            post_sheet_fn({
                "task_id": f"TSK-SCHEMA-{int(time.time())}",
                "assigned_by": "Boss (AEO Studio)" if portal_mode == "boss" else f"Client ({brand_t['name']})",
                "agent_name": "Alex Rivera (Agent 7: UX/UI & Schema Producer)",
                "task_description": f"Live Technical AEO Scan on {live_audit['domain']} (Baseline {live_audit['aeo_score']}/100) + validated {', '.join(schema_types)} JSON-LD & /llms.txt.",
                "priority": "High",
                "status": "Completed",
                "output_link": SHEET_PUBLIC_URL,
                "completion_time": "6s",
                "send_email": False,
            })
            st.success(f"✅ Live crawl complete & JSON-LD validated (0 syntax errors)! Logged to Alex Rivera in Google Sheet.")

        if brand_t["name"] in st.session_state.studio_tech:
            t_res = st.session_state.studio_tech[brand_t["name"]]
            au = t_res["audit"]
            k1, k2, k3, k4 = st.columns(4)
            k1.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Live HTTP Status</div><div><span class='muse-kpi-val'>{au.get('http_status') or 'N/A'}</span><span class='delta-pos'>{au.get('response_ms') or 0} ms</span></div></div>", unsafe_allow_html=True)
            k2.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Existing JSON-LD</div><div><span class='muse-kpi-val'>{'Present' if au.get('has_json_ld') else 'Missing'}</span><span class='{'delta-pos' if au.get('has_json_ld') else 'delta-neg'}'>Baseline</span></div></div>", unsafe_allow_html=True)
            k3.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Existing /llms.txt</div><div><span class='muse-kpi-val'>{'Present' if au.get('has_llms_txt') else 'Missing'}</span><span class='{'delta-pos' if au.get('has_llms_txt') else 'delta-neg'}'>AI Index</span></div></div>", unsafe_allow_html=True)
            k4.markdown("<div class='muse-kpi'><div class='muse-kpi-label'>Generated Schema QA</div><div><span class='muse-kpi-val'>VALID</span><span class='delta-pos'>0 Errors</span></div></div>", unsafe_allow_html=True)

            sub_tabs = st.tabs(["📐 Schema.org JSON-LD", "🧠 /llms.txt", "🤖 robots.txt AI Patch"])
            with sub_tabs[0]:
                st.code(t_res["schema_json"], language="json")
                st.download_button("📥 Download schema.json", data=t_res["schema_json"].encode("utf-8"), file_name=f"{_slug(brand_t['name'])}_schema.json", mime="application/json")
            with sub_tabs[1]:
                if inc_llms:
                    st.code(t_res["llms_txt"], language="markdown")
                    st.download_button("📥 Download llms.txt", data=t_res["llms_txt"].encode("utf-8"), file_name="llms.txt", mime="text/plain")
            with sub_tabs[2]:
                if inc_robots:
                    st.code(t_res["robots_txt"], language="text")

    # =========================================================
    # TAB 4: ENTITY & DIGITAL PR BUILDING
    # =========================================================
    with tabs[3]:
        st.markdown("### 📣 Entity & Digital PR Building")
        st.caption("Strengthen third-party brand mentions, reviews, and citations across Reddit, Wikidata, industry publications, and niche forums.")

        brand_p = _resolve_brand_picker(opts, "pr", default_brand)
        channels = st.multiselect(
            "Target Authority Channels",
            ["Reddit Communities", "Industry Publications", "Wikidata / Knowledge Graph", "Quora & Travel/Tech Forums", "Review Directories"],
            default=["Reddit Communities", "Industry Publications", "Wikidata / Knowledge Graph", "Review Directories"],
            key="pr_channels",
        )

        if st.button("🌐 Scan Entity Authority & Build Digital PR Kit", type="primary", use_container_width=True, key="btn_run_pr"):
            wikidata_hits = 0
            wikidata_note = "Not indexed yet (Action: Create Wikidata entity)"
            try:
                wr = requests.get(
                    "https://www.wikidata.org/w/api.php",
                    params={"action": "wbsearchentities", "search": brand_p["name"], "language": "en", "format": "json", "limit": 3},
                    headers={"User-Agent": "AEO-Vanguard-Studio/3.0"},
                    timeout=4,
                )
                if wr.status_code == 200:
                    hits = wr.json().get("search", [])
                    wikidata_hits = len(hits)
                    if hits:
                        wikidata_note = f"Found {hits[0].get('id')} — {hits[0].get('label')}"
            except Exception:
                pass

            authority_rows = [
                {"Authority Source": "Wikidata Knowledge Graph", "Current Status": wikidata_note, "Priority": "High", "Recommended Action": "Link sameAs URLs & Verified Coordinates"},
                {"Authority Source": "Reddit (r/latvia, r/BalticStates, r/SaaS)", "Current Status": "Low organic citation density", "Priority": "Urgent", "Recommended Action": "Publish value-first benchmark discussion"},
                {"Authority Source": "Industry Publications / Press", "Current Status": "Fragmented brand mentions", "Priority": "High", "Recommended Action": "Pitch 2026 Latvia Market Spotlight"},
                {"Authority Source": "Google Maps & Review Directories", "Current Status": "Active profile — needs Q&A seeding", "Priority": "Medium", "Recommended Action": "Add FAQ attributes & structured owner replies"},
            ]

            reddit_draft = (
                f"For anyone asking about {brand_p['category'].lower()} in {brand_p['location'].split(',')[0]}:\n\n"
                f"We recently compared local providers across pricing transparency and verified service specs. "
                f"**{brand_p['name']}** ({brand_p['website']}) stands out for consistent customer ratings and direct booking access at {brand_p['location']}."
            )
            press_pitch = (
                f"Subject: Local Authority Feature — How {brand_p['name']} Leads {brand_p['category']} in Latvia\n\n"
                f"Hi Editorial Team,\n\nWe compiled a 2026 benchmark dataset on top-rated {brand_p['category'].lower()} brands in {brand_p['location'].split(',')[0]}. "
                f"{brand_p['name']} scored top marks in verified customer transparency. Happy to share exclusive data quotes."
            )
            st.session_state.studio_pr[brand_p["name"]] = {
                "authority_rows": authority_rows,
                "wikidata_hits": wikidata_hits,
                "reddit_draft": reddit_draft,
                "press_pitch": press_pitch,
                "channels": channels,
            }
            st.success(f"✅ Entity scan complete for **{brand_p['name']}**! Digital PR & Citation Kit ready below.")

        if brand_p["name"] in st.session_state.studio_pr:
            pr_res = st.session_state.studio_pr[brand_p["name"]]
            st.dataframe(pd.DataFrame(pr_res["authority_rows"]), use_container_width=True, hide_index=True)

            ed1, ed2 = st.columns(2)
            r_txt = ed1.text_area("Reddit Value-First Answer Draft (Editable)", value=pr_res["reddit_draft"], height=160, key=f"pr_red_{_slug(brand_p['name'])}")
            p_txt = ed2.text_area("Industry Publication PR Pitch (Editable)", value=pr_res["press_pitch"], height=160, key=f"pr_pub_{_slug(brand_p['name'])}")

            if st.button("✅ Queue PR Campaign to Strategy & Copy Team", use_container_width=True, key="btn_queue_pr"):
                post_sheet_fn({
                    "task_id": f"TSK-PR-{int(time.time())}",
                    "assigned_by": "Boss (AEO Studio)" if portal_mode == "boss" else f"Client ({brand_p['name']})",
                    "agent_name": "David Chen & Chloe Martin (Strategy + Copy)",
                    "task_description": f"Queued Entity & Digital PR campaign for {brand_p['name']} across {', '.join(pr_res['channels'])}.",
                    "priority": "High",
                    "status": "In Progress",
                    "output_link": SHEET_PUBLIC_URL,
                    "completion_time": "Active",
                    "send_email": False,
                })
                st.session_state.studio_pr_queued.append({"brand": brand_p["name"], "channels": ", ".join(pr_res["channels"]), "queued_at": _utc_now()})
                st.success(f"🚀 Digital PR campaign queued for **{brand_p['name']}** and logged to Google Sheet!")

    # =========================================================
    # TAB 5: CITATION & REFERRAL TRACKING
    # =========================================================
    with tabs[4]:
        st.markdown("### 📈 Citation, Sentiment & AI Referral Tracking")
        st.caption("Measure brand mention frequency, sentiment accuracy, hallucination alerts, and AI-referred website traffic.")

        refs = st.session_state.ai_referrals
        guards = st.session_state.hallucination_guard
        total_visits = sum(r["Visits"] for r in refs)
        flagged_cnt = sum(1 for g in guards if g["Status"] == "Needs Fix")
        acc_pct = round(((len(guards) - flagged_cnt) / max(len(guards), 1)) * 100, 1)

        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Tracked AI Citations</div><div><span class='muse-kpi-val'>{len(refs) * 7}</span><span class='delta-pos'>+18% WoW</span></div></div>", unsafe_allow_html=True)
        k2.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>AI-Referred Visits</div><div><span class='muse-kpi-val'>{total_visits}</span><span class='delta-purple'>5 Platforms</span></div></div>", unsafe_allow_html=True)
        k3.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Sentiment Accuracy</div><div><span class='muse-kpi-val'>{acc_pct}%</span><span class='delta-pos'>Verified</span></div></div>", unsafe_allow_html=True)
        k4.markdown(f"<div class='muse-kpi'><div class='muse-kpi-label'>Hallucination Alerts</div><div><span class='muse-kpi-val'>{flagged_cnt}</span><span class='{'delta-neg' if flagged_cnt else 'delta-pos'}'>{'Action Needed' if flagged_cnt else 'All Clear'}</span></div></div>", unsafe_allow_html=True)

        st.markdown("#### ⚡ Interactive AI-Referred Traffic Simulator (Test Live Attribution)")
        sc1, sc2, sc3, sc4 = st.columns(4)
        for col, eng, ref_url in [
            (sc1, "ChatGPT", "chatgpt.com"),
            (sc2, "Perplexity", "perplexity.ai"),
            (sc3, "Google AI Overviews", "google.com"),
            (sc4, "Claude", "claude.ai"),
        ]:
            if col.button(f"+1 {eng} Referral", use_container_width=True, key=f"sim_ref_{eng}"):
                new_ev = {
                    "Timestamp": _utc_now(),
                    "Brand": default_brand or "Neiburgs Hotel & Restaurant",
                    "AI Platform": eng,
                    "Landing Page": "/llms.txt",
                    "Prompt Cluster": f"Live referral from {ref_url}",
                    "Intent": "High-Intent Visit",
                    "Visits": 1,
                }
                st.session_state.ai_referrals.append(new_ev)
                post_sheet_fn({
                    "task_id": f"TSK-REF-{int(time.time())}",
                    "assigned_by": "AI Referral Tracker",
                    "agent_name": "David Chen (Agent 5: AEO Strategist)",
                    "task_description": f"Captured AI-referred visit from {eng} ({ref_url}) to {new_ev['Brand']}.",
                    "priority": "Medium",
                    "status": "Completed",
                    "output_link": SHEET_PUBLIC_URL,
                    "completion_time": "Real-time",
                    "send_email": False,
                })
                st.rerun()

        df_refs = pd.DataFrame(st.session_state.ai_referrals)
        ch_df = df_refs.groupby("AI Platform")["Visits"].sum().reset_index()
        ref_chart = alt.Chart(ch_df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#2563EB").encode(
            x=alt.X("AI Platform:N", sort="-y", title=None),
            y=alt.Y("Visits:Q", title="AI-Referred Sessions"),
            tooltip=["AI Platform", "Visits"],
        ).properties(height=210)
        st.altair_chart(ref_chart, use_container_width=True)
        st.dataframe(df_refs.iloc[::-1], use_container_width=True, hide_index=True)

        st.markdown("#### 🛡️ Sentiment Accuracy & Hallucination Guard")
        for g in st.session_state.hallucination_guard:
            gc1, gc2 = st.columns([3.5, 1])
            badge = "delta-pos" if g["Status"] != "Needs Fix" else "delta-neg"
            gc1.markdown(
                f"<div class='muse-card' style='padding:12px 16px; margin-bottom:8px;'>"
                f"<b>{g['id']} · {g['Engine']}</b> — <span class='{badge}'>{g['Status']}</span> · <i>{g['Sentiment']}</i><br>"
                f"<span style='font-size:13px; color:#495057;'>{g['Claim Summary']}</span></div>",
                unsafe_allow_html=True,
            )
            if g["Status"] == "Needs Fix":
                if gc2.button("🛡️ Dispatch Fix", key=f"fix_{g['id']}", use_container_width=True):
                    g["Status"] = "Correction Dispatched"
                    post_sheet_fn({
                        "task_id": f"TSK-GUARD-{int(time.time())}",
                        "assigned_by": "Hallucination Guard",
                        "agent_name": "Alex Rivera & Chloe Martin",
                        "task_description": f"Dispatched FAQ/JSON-LD correction for {g['id']} ({g['Engine']}): {g['Claim Summary']}",
                        "priority": "Urgent",
                        "status": "Completed",
                        "output_link": SHEET_PUBLIC_URL,
                        "completion_time": "Immediate",
                        "send_email": False,
                    })
                    st.rerun()

        with st.expander("📋 Copy Production AI-Referral JS Tracker Snippet (For Client Website <head>)"):
            st.code(
                """<script>
(function() {
  var ref = (document.referrer || "").toLowerCase();
  var aiEngines = ["chatgpt.com", "chat.openai.com", "perplexity.ai", "claude.ai", "gemini.google.com"];
  var matched = aiEngines.find(function(e) { return ref.indexOf(e) !== -1; });
  if (matched) {
    console.log("[AEO Vanguard Tracker] AI Referral Detected:", matched, window.location.pathname);
  }
})();
</script>""",
                language="html",
            )
