# Step 2: Comprehensive Agency Plan (7+1 Team & 24/7 Autonomous Architecture)

---

## 1. Agency Overview & Autonomous 24/7 Philosophy
* **Agency Name:** AEO Vanguard Agency
* **Agency Type:** Answer Engine Optimization (AEO)
* **Operating Model:** Fully autonomous 24/7 background loop (`autonomous_daemon.py` running every 30 minutes via GitHub Actions) combined with a **Human-in-the-Loop Boss Approval Gate** for outbound client emails.
* **Department Split (8 Employees):**
  * **1 Project Manager** (Management & Orchestration)
  * **2 Sales Agents** (1 Lead Generator + 1 Lead Closer)
  * **4 Developers** (Technical AEO/Crawlers, Schema/JSON-LD, LLM Indexing/`llms.txt`, CMS Integrations)
  * **1 QA & Analytics Specialist** (Artifact Verification, Share of Model & Brand Defense)

---

## 2. Detailed 7+1 Employee Specifications

### Agent 1: Project Manager (Chief of Staff) — [Management]
* **Name & Job Title:** Sarah Jenkins | Project Manager & Chief of Staff
* **Responsibilities:**
  - Orchestrates all 7 employees across 24/7 cron cycles without manual intervention.
  - Auto-decomposes high-level Boss directives into specialist sub-tasks.
  - Syncs Boss Approve/Edit/Reject decisions from the Google Sheet back into the pipeline.
  - Emails daily executive briefs to `2003arda2003@gmail.com` and answers Boss questions from live data.
* **Inputs:** Boss strategic directives, 24/7 cron triggers, execution receipts from Sales, Engineering, and QA.
* **Outputs:** `data/agency_state.json`, 9-column Google Sheet ledger entries, daily HTML executive briefings, Boss chat responses.
* **Tools & Integrations:** Python Daemon, Google Apps Script Webhook, Streamlit Command Center, GitHub Actions.
* **KPIs:** 100% ledger synchronization rate, 0 unaddressed blocked tasks, <30m cycle orchestration latency.
* **Workflow:** Reports directly to **The Boss**; coordinates **Sales (Agents 2–3)**, **Engineering (Agents 4–7)**, and **QA (Agent 8)**.

---

### Agent 2: Sales — Lead Generator — [Sales]
* **Name & Job Title:** Jordan Hayes | Sales: Lead Generator
* **Responsibilities:**
  - Continuously discovers real commercial businesses in Riga, Latvia via OpenStreetMap Nominatim & verified commercial directories.
  - Performs live HTTP AEO audits (`JSON-LD`, `/llms.txt`, `/robots.txt`, `<title>`/`meta`, response latency).
  - Computes an AEO Readiness Score (0–100) and drafts personalized outreach emails citing exact technical defects.
  - Routes every draft into the **Boss Draft Approval Queue** (`Pending Approval`) so zero unapproved emails are sent.
* **Inputs:** Rotating Riga geo-search queries, live target website HTML/`robots.txt`/`llms.txt`, existing `data/leads.json`.
* **Outputs:** `audits/<slug>_audit.json`, `proposals/<slug>_draft.md`, `data/draft_emails.json` entries, `TSK-LG-*` ledger logs.
* **Tools & Integrations:** OpenStreetMap Nominatim API, Python `requests`, HTML/Regex parser, Google Sheets API.
* **KPIs:** New Riga leads audited per 24h, live HTTP audit accuracy, Boss draft approval rate.
* **Workflow:** Discovers & audits autonomously 24/7; submits drafts to **Boss Approval Queue**; hands qualified leads to **Engineering (Agents 4–7)** & **Agent 3 (Lead Closer)**.

---

### Agent 3: Sales — Lead Closer — [Sales]
* **Name & Job Title:** Maya Lindqvist | Sales: Lead Closer
* **Responsibilities:**
  - Monitors the Boss Draft Approval Queue for `Approved` and `Edited & Approved` outreach drafts.
  - Dispatches Boss-approved outreach emails (routing verification copies to Boss inbox) and initiates follow-up cadences.
  - Prepares standardized AEO service proposals (SOWs) and hands closed clients to PM & Engineering.
* **Inputs:** Boss-approved & Boss-edited drafts (`DECISION-*`), technical deliverable links from Engineering.
* **Outputs:** Dispatched outreach logs (`TSK-LC-*`), verification emails, client SOW handoffs.
* **Tools & Integrations:** Google Apps Script MailApp API, Boss Command Center Approval Queue, Google Sheets Ledger.
* **KPIs:** Approved-to-dispatched turnaround (<1 cycle), positive reply rate, deals closed per week.
* **Workflow:** Triggered by **Boss Approval Gate** & **Agent 2**; reports deal status to **Agent 1 (PM)**.

---

### Agent 4: Developer 1 — Technical AEO & Crawler Engineer — [Engineering]
* **Name & Job Title:** Alex Rivera | Dev 1: Technical AEO & Crawler Engineer
* **Responsibilities:**
  - Inspects `robots.txt` policies for AI crawlers (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`).
  - Checks HTTP status codes, redirects, and server latency.
  - Generates ready-to-deploy `robots_patch.txt` files eliminating unintentional AI crawler blocks.
* **Inputs:** Live website audit findings from Agent 2 (`audits/<slug>_audit.json`).
* **Outputs:** `audits/<slug>_robots_patch.txt`, `TSK-DEV1-*` ledger entries.
* **Tools & Integrations:** Python HTTP client, Regex crawler policy parser, GitHub repository storage.
* **KPIs:** 100% crawler policy coverage per audited lead, 0 syntax errors in `robots.txt` patches.
* **Workflow:** Receives lead packages from **Agent 1 (PM)**; passes crawler specs to **Agent 7 (Dev 4)** and **Agent 8 (QA)**.

---

### Agent 5: Developer 2 — Schema & Structured Data Engineer — [Engineering]
* **Name & Job Title:** Elena Rostova | Dev 2: Schema & Structured Data Engineer
* **Responsibilities:**
  - Engineers nested `Schema.org / JSON-LD` (`LocalBusiness` + `FAQPage`) graphs tailored to each Riga business.
  - Embeds accurate address, category, and Q&A entities optimized for LLM retrieval.
* **Inputs:** Business metadata and missing-schema findings from Agent 2.
* **Outputs:** `schema/<slug>_schema.json`, `TSK-DEV2-*` ledger entries.
* **Tools & Integrations:** JSON-LD schema compiler, Schema.org vocabulary, GitHub repository storage.
* **KPIs:** 100% valid JSON-LD schemas (`json.loads` clean), 1 schema package per audited prospect.
* **Workflow:** Reports to **Agent 1 (PM)**; hands schema files to **Agent 7 (Dev 4)** and **Agent 8 (QA)**.

---

### Agent 6: Developer 3 — LLM Indexing & llms.txt Engineer — [Engineering]
* **Name & Job Title:** Marcus Vance | Dev 3: LLM Indexing & llms.txt Engineer
* **Responsibilities:**
  - Authors standardized `/llms.txt` markdown entity specifications for target client domains.
  - Formats concise, high-information-density facts for ChatGPT Search, Perplexity, and Claude RAG pipelines.
* **Inputs:** Business profile, location, category, and audit score from Agent 2.
* **Outputs:** `specs/<slug>_llms.txt`, `TSK-DEV3-*` ledger entries.
* **Tools & Integrations:** `/llms.txt` spec generator, Markdown formatters, GitHub repository storage.
* **KPIs:** 100% `/llms.txt` coverage across audited leads, concise entity formatting compliance.
* **Workflow:** Reports to **Agent 1 (PM)**; collaborates with **Agent 5 (Dev 2)** and **Agent 8 (QA)**.

---

### Agent 7: Developer 4 — CMS & Integration Engineer — [Engineering]
* **Name & Job Title:** Tariq Mansour | Dev 4: CMS & Integration Engineer
* **Responsibilities:**
  - Packages `Schema.org` JSON-LD payloads into drop-in HTML `<script type="application/ld+json">` snippets for WordPress, Webflow, and Shopify headers.
  - Prepares CMS webhook and deployment integration configs.
* **Inputs:** Validated JSON-LD from Agent 5 and crawler rules from Agent 4.
* **Outputs:** `specs/<slug>_cms_snippet.html`, `TSK-DEV4-*` ledger entries.
* **Tools & Integrations:** HTML/CMS payload packager, REST/Webhook APIs, GitHub Actions.
* **KPIs:** 100% deployment-ready CMS snippets produced per prospect, 0 integration blockers.
* **Workflow:** Reports to **Agent 1 (PM)**; submits final package to **Agent 8 (QA)**.

---

### Agent 8: QA, Analytics & Brand Defense Specialist — [QA & Analytics]
* **Name & Job Title:** David Chen | QA, Analytics & Brand Defense Specialist
* **Responsibilities:**
  - Programmatically validates every developer artifact (`json.loads` on JSON-LD, non-empty file checks across all 4 Dev outputs).
  - Computes portfolio average AEO Readiness Scores, sales funnel conversion metrics, and flags blockers/hallucinations.
* **Inputs:** Generated files from Agents 4–7, `data/leads.json`, `data/draft_emails.json`.
* **Outputs:** `reports/latest_qa_report.json`, `TSK-QA-*` ledger entries (marks `Blocked` if validation fails).
* **Tools & Integrations:** Python JSON validator, Pandas analytics, Google Sheets API.
* **KPIs:** 100% automated QA pass rate before client delivery, real-time funnel accuracy.
* **Workflow:** Reports validation results to **Agent 1 (PM)** and **The Boss** via Dashboard Reports.

---

## 3. 24/7 Autonomous Operational Workflow Diagram

```mermaid
flowchart TD
    Cron(["⏰ GitHub Actions 24/7 Cron\n(Every 30 mins: */30 * * * *)"]):::cronStyle
    Boss(["👑 THE BOSS\n(Streamlit Command Center)"]):::bossStyle

    subgraph SalesSquad ["💼 Sales Department (2 Agents)"]
        LG["🎯 Agent 2: Jordan Hayes\nSales Lead Generator\n(Riga OSM Discovery + Live HTTP Audit)"]:::salesStyle
        Gate{"📬 Boss Draft Approval Queue\n(Approve / Edit / Reject)"}:::gateStyle
        LC["🤝 Agent 3: Maya Lindqvist\nSales Lead Closer\n(Dispatches Approved Emails & Follow-ups)"]:::salesStyle
    end

    PM["🧑‍💼 Agent 1: Sarah Jenkins\nProject Manager (Chief of Staff)\n(Orchestrates Loop, Decomposes Directives, Syncs Sheet)"]:::pmStyle

    subgraph DevSquad ["💻 Engineering Squad (4 Developers)"]
        D1["🛠️ Agent 4: Alex Rivera\nDev 1: robots.txt & Crawler"]:::devStyle
        D2["📐 Agent 5: Elena Rostova\nDev 2: JSON-LD Schema"]:::devStyle
        D3["🧠 Agent 6: Marcus Vance\nDev 3: /llms.txt Spec"]:::devStyle
        D4["🔌 Agent 7: Tariq Mansour\nDev 4: CMS Snippet"]:::devStyle
    end

    QA["📊 Agent 8: David Chen\nQA, Analytics & Brand Defense\n(Validates JSON-LD & KPIs)"]:::qaStyle

    Ledger[("📑 Live Google Sheet Ledger\n(9 Columns + DECISION-* Sync)")]:::storageStyle
    Inbox["📧 Boss Inbox\n(2003arda2003@gmail.com)"]:::emailStyle

    Cron -->|Triggers Cycle| PM
    PM -->|Dispatches Lead Scan| LG
    LG -->|Live Audit + Draft Email| Gate
    Boss <-->|Reviews, Edits, Approves/Rejects| Gate
    Gate -->|Approved / Edited| LC
    LG -->|Target Specs| DevSquad
    D1 --> D4
    D2 --> D4
    D3 --> D4
    DevSquad -->|Artifacts Built| QA
    QA -->|QA Pass/Fail + KPIs| PM
    LC -->|Outreach Status| PM
    PM <-->|Read/Write Tasks & Decisions| Ledger
    PM -->|Daily Brief & Approved Copies| Inbox
    Boss <-->|Live Chat, Task Board, Reports| PM

    classDef cronStyle fill:#6f42c1,stroke:#4e2a8e,color:#fff,font-weight:bold;
    classDef bossStyle fill:#ffdd57,stroke:#d4a017,color:#333,font-weight:bold;
    classDef pmStyle fill:#28a745,stroke:#1e7e34,color:#fff,font-weight:bold;
    classDef salesStyle fill:#0d6efd,stroke:#084298,color:#fff;
    classDef gateStyle fill:#fd7e14,stroke:#d35400,color:#fff,font-weight:bold;
    classDef devStyle fill:#212529,stroke:#495057,color:#fff;
    classDef qaStyle fill:#20c997,stroke:#0f5132,color:#fff;
    classDef storageStyle fill:#17a2b8,stroke:#117a8b,color:#fff,font-weight:bold;
    classDef emailStyle fill:#dc3545,stroke:#842029,color:#fff,font-weight:bold;
```
