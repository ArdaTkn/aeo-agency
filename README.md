# 🟣 AEO Vanguard Agency — Dual-Portal 24/7 Autonomous AEO Platform

An autonomous **Answer Engine Optimization (AEO)** agency featuring a **Museweb-inspired Dual-Portal SaaS Dashboard** (**Admin / Boss Portal** + **Client Portal**), a **17-column `Book1.xlsx` Lead CRM** targeting **1,000 leads**, **8 specialized AI employees**, and **24/7 cloud automation** via GitHub Actions + Google Sheets.

---

## 🔗 Live Links & Dual-Portal Credentials
* **Team Members:** Arda Tekin · Aybars Altınyay · Ilkin Ege Kesen
* **Live Hosted Platform:** [aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app](https://aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app)
  * **👑 Admin / Boss Portal:** `boss` / `aeo2026` *(or Lecturer: `lecturer` / `gradeA`)*
  * **🏢 Client Portal:** `client` / `client2026` *(or `neiburgs` / `gold2026`)*
* **Live Google Sheet Ledger:** [AEO Agency Ledger](https://docs.google.com/spreadsheets/d/1gg-cqQ1Fctq1Cmq1PFBdkBdMntjxho6NtMOg9IJhk2E/edit?usp=sharing)
* **24/7 Cron Workflow:** [`.github/workflows/autonomous_agency_24x7.yml`](.github/workflows/autonomous_agency_24x7.yml)
* **Executive Blueprint:** [`AEO_AGENCY_BLUEPRINT.md`](AEO_AGENCY_BLUEPRINT.md)
* **Detailed 8-Role Plan & Diagram:** [`AGENCY_PLAN.md`](AGENCY_PLAN.md)
* **Step 0 Approved Proposal:** [`STEP0_AGENCY_PROPOSAL.md`](STEP0_AGENCY_PROPOSAL.md)

---

## 👥 8-Employee Autonomous Roster

| Agent | Name | Department | Role & Responsibility |
|---|---|---|---|
| **Agent 1** | **Jordan Hayes** | Sales Team | **AEO Lead Generator (1,000 Target):** 24/7 discovery across all of Latvia (12 cities × 18 categories = 216 queries, 5 leads/cycle), extracts email/phone/FB/IG/X/Reddit/Google Maps, live HTTP AEO audit & 17-column CRM. |
| **Agent 2** | **Maya Lindqvist** | Sales Team | **AEO Lead Closer:** Prepares Silver/Gold/Platinum proposals (`View / Edit / Send`), tracks `response` & `onboarding`. |
| **Agent 3** | **Elena Rostova** | Client & Growth | **Account Manager / Account Director:** Client Portal bridge; manages onboarding profiles, expectations & uploaded raw assets/suggestions. |
| **Agent 4** | **Marcus Vance** | Client & Growth | **Business Development Manager:** Manages Silver ➔ Gold ➔ Platinum upgrades and account expansion. |
| **Agent 5** | **David Chen** | Strategy | **AEO Brand & Content Strategist:** Researches ChatGPT/Perplexity/Claude competitors, citation gaps & QA analytics. |
| **Agent 6** | **Chloe Martin** | Creative & Production | **Creative Director & AEO Copywriter:** Writes `/llms.txt`, FAQ copy, comparison tables & outreach scripts. |
| **Agent 7** | **Alex Rivera** | Creative & Production | **UX/UI & AEO Schema/Visual Producer:** Builds `JSON-LD` schemas, `robots.txt` AI patches, CMS snippets & visual audit cards. |
| **Agent 8** | **Sarah Jenkins** | Management | **Project Manager (Chief of Staff):** Orchestrates 24/7 loop, audits all 7 agents, syncs Google Sheets, sends daily emails & runs AI Advisor chat. |

---

## 🧭 Key Features
1. **Admin / Boss Dashboard:**
   - **Museweb SaaS Analytics:** 4 live KPI cards, AEO Visibility & Client Pipeline trend chart, Package Mix donut chart, and 24/7 heartbeat monitor.
   - **`Book1.xlsx` 17-Column Lead CRM:** Progress bar to 1,000 leads, live filtering, `response` & `onboarding` updater, and one-click **`Book1_AEO_Leads.xlsx`** download.
   - **Proposals Queue (`View / Edit / Send`):** Approve, edit, or reject Lead Generator drafts before Lead Closer dispatches.
   - **8 Agents (`Doing` & `Done`) + Live Task Board + PM Auto-Decompose + Real-Data AI Advisor Chat.**
2. **Client Dashboard:**
   - **Welcome & Profile Setup:** Configure brand voice, CMS stack, target ChatGPT/Perplexity queries, and competitors.
   - **My Profile & Package:** View active **Silver (€1,290) / Gold (€2,490) / Platinum (€4,900)** plan and request upgrades.
   - **AEO Delivery Metrics:** Track deployed JSON-LD schemas, `/llms.txt` & FAQ content, AI citations, and Share of Model (%).
   - **Upload Assets & Suggestions:** Upload raw graphics/docs and text instructions directly to Account Director Elena Rostova for next delivery.

---

## 🚀 Local Setup

```bash
git clone https://github.com/ArdaTkn/aeo-agency.git
cd aeo-agency
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 autonomous_daemon.py --leads 5
streamlit run app.py
```
