# 🚀 AEO Vanguard Agency — 24/7 Autonomous Multi-Agent AI System

An autonomous **Answer Engine Optimization (AEO)** agency built on the `ai-employees` architecture. It runs **24/7 in the cloud** (via GitHub Actions every 30 minutes), discovers real local businesses in Riga, runs live HTTP AEO audits, builds Schema.org/`llms.txt`/`robots.txt` engineering deliverables, queues personalized outreach drafts for **Boss Approval (Approve / Edit / Reject)**, and syncs everything live with a **9-column Google Sheet Ledger** and the **Boss Command Center Dashboard**.

---

## 🔗 Live Links & Test Credentials
* **Live Boss Command Center Dashboard:** [aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app](https://aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app)
  * **Boss Login:** `boss` / `aeo2026`
  * **Lecturer Verification Login:** `lecturer` / `gradeA`
* **Live Google Sheet Activity Ledger:** [AEO Agency Ledger](https://docs.google.com/spreadsheets/d/1gg-cqQ1Fctq1Cmq1PFBdkBdMntjxho6NtMOg9IJhk2E/edit?usp=sharing)
* **24/7 Cloud Scheduler:** [`.github/workflows/autonomous_agency_24x7.yml`](.github/workflows/autonomous_agency_24x7.yml)
* **Configuration:** [`.installed.json`](.installed.json)
* **Detailed 7+1 Role Plan & Diagram:** [`AGENCY_PLAN.md`](AGENCY_PLAN.md)
* **Step 0 Approved Proposal:** [`STEP0_AGENCY_PROPOSAL.md`](STEP0_AGENCY_PROPOSAL.md)

---

## 👥 The 8-Employee Autonomous Team (1 PM + 2 Sales + 4 Devs + 1 QA)

| Agent ID | Name | Department | Role & Responsibility |
|---|---|---|---|
| **Agent 1** | **Sarah Jenkins** | Management | **Project Manager (Chief of Staff):** Orchestrates 24/7 cycles, auto-decomposes Boss directives, syncs Google Sheets, emails daily executive briefs, answers Boss chat from real data. |
| **Agent 2** | **Jordan Hayes** | Sales | **Sales: Lead Generator:** Discovers Riga storefronts via OpenStreetMap, performs live HTTP AEO audits (`JSON-LD`, `/llms.txt`, `robots.txt`), scores 0–100, and queues draft emails for Boss approval. |
| **Agent 3** | **Maya Lindqvist** | Sales | **Sales: Lead Closer:** Monitors Boss-approved drafts, dispatches approved outreach, manages follow-ups & SOWs. |
| **Agent 4** | **Alex Rivera** | Engineering | **Dev 1 (Technical AEO & Crawler):** Audits `robots.txt` and generates AI-crawler `Allow` patches (`audits/*_robots_patch.txt`). |
| **Agent 5** | **Elena Rostova** | Engineering | **Dev 2 (Schema Engineer):** Generates `LocalBusiness` + `FAQPage` JSON-LD (`schema/*_schema.json`). |
| **Agent 6** | **Marcus Vance** | Engineering | **Dev 3 (LLM Indexing):** Authors standardized `/llms.txt` specs (`specs/*_llms.txt`). |
| **Agent 7** | **Tariq Mansour** | Engineering | **Dev 4 (CMS Integration):** Packages drop-in HTML CMS header snippets (`specs/*_cms_snippet.html`). |
| **Agent 8** | **David Chen** | QA & Analytics | **QA, Analytics & Brand Defense:** Programmatically validates JSON-LD artifacts, tracks AEO scores & conversion funnel (`reports/latest_qa_report.json`). |

---

## ⚙️ How the 24/7 Autonomous Loop Works

1. **Automated 24/7 Trigger:** GitHub Actions executes `python3 autonomous_daemon.py --leads 1` every 30 minutes (`*/30 * * * *`) — zero manual intervention needed.
2. **Real Discovery & Live HTTP Audit:** Agent 2 finds a new business in Riga, crawls its live website, checks `JSON-LD`, `/llms.txt`, and `robots.txt`, calculates an AEO score, and drafts a tailored outreach email.
3. **Boss Draft Approval Gate:** Drafts appear automatically in the **📬 Boss Draft Approval Queue** inside the Streamlit Dashboard, where the Boss can **Approve**, **Edit & Approve**, or **Reject**.
4. **Lead Closer + 4 Developers + QA:** Approved emails are dispatched by Agent 3; Agents 4–7 build real technical files on disk; Agent 8 validates JSON-LD syntax; Agent 1 logs all 9-column records to Google Sheets and emails daily briefs.

---

## 🚀 Local Setup & Deployment

```bash
git clone https://github.com/ArdaTkn/aeo-agency.git
cd aeo-agency
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run one autonomous cycle manually
python3 autonomous_daemon.py --leads 1

# Launch the Boss Command Center Dashboard
streamlit run app.py
```

### Streamlit Community Cloud Deployment
Deploy `app.py` on [share.streamlit.io](https://share.streamlit.io) pointing to `ArdaTkn/aeo-agency` (`main` branch).
