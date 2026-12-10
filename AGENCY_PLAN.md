# Step 2: Comprehensive Agency Plan (8-Employee AEO Agency + Dual Portal)

**Team Members:** Arda Tekin · Aybars Altınyay · Ilkin Ege Kesen

---

## 1. Agency Overview & Dual-Portal Operating Model
* **Agency Name:** AEO Vanguard Agency
* **Agency Type:** Answer Engine Optimization (AEO)
* **24/7 Cloud Execution:** `autonomous_daemon.py` runs autonomously every 30 minutes via GitHub Actions (`*/30 * * * *`, 5 new leads per cycle across 12 Latvian cities × 18 categories = 216 queries), discovering businesses across all of Latvia, extracting contact/social CRM signals into the 17-column `Book1.xlsx` schema, running live HTTP AEO audits, and routing proposals for Boss approval.
* **Dual-Portal Dashboard:**
  * **Admin / Boss Portal:** Live 8-agent Doing/Done tracker, 1,000-Lead 17-column CRM (`Book1.xlsx` + `.xlsx` export), Proposals Queue (`View / Edit / Send`), Client Requests monitor, and AI Advisor chat.
  * **Client Portal:** Welcome & Profile Setup, Enrolled Package (`Silver` / `Gold` / `Platinum`), Live AEO Deliverables Dashboard (JSON-LD schemas, `/llms.txt` & FAQ content, AI citations, Share of Model %), and Raw Graphic / Text Suggestion Uploader.

---

## 2. Detailed 8-Employee Specifications (Sales 2 · Dev/Client/Strategy/Creative 5 · PM 1)

### Agent 1: Jordan Hayes — Sales: AEO Lead Generator (Target: 1,000 Leads)
* **Responsibilities:** Discovers businesses across all of Latvia (12 cities × 18 categories) via OpenStreetMap Nominatim & verified commercial directories, extracts email/phone/FB/IG/X/Reddit/Google Maps, performs live HTTP AEO audits (`JSON-LD`, `/llms.txt`, `robots.txt`), scores 0–100, and fills the 17-column `Book1.xlsx` CRM.
* **Inputs:** Rotating 216-query Latvia matrix, live website HTML, existing `data/leads.json`.
* **Outputs:** 17-column CRM entries, `audits/<slug>_audit.json`, draft queue items (`Pending Review`).
* **Tools:** OpenStreetMap Nominatim API, Python `requests`, Regex/HTML extractors, Google Sheets.
* **KPIs:** Progress toward 1,000 leads, live audit accuracy, contact/social extraction coverage.
* **Workflow:** Reports to **Sarah Jenkins (PM)**; hands audited leads to **Maya Lindqvist (Lead Closer)** & Creative/Strategy squad.

### Agent 2: Maya Lindqvist — Sales: AEO Lead Closer (Proposals & Onboarding)
* **Responsibilities:** Prepares Silver/Gold/Platinum AEO proposals (`ready to send`: View / Edit / Send), executes Boss-approved outreach, tracks `response` (`yes`/`no`/`waiting`) and `onboarding` (`sent`/`registered`/`onboarded`).
* **Inputs:** Audited leads from Agent 1, Boss decisions (`DECISION-*`).
* **Outputs:** `proposals/<slug>_proposal.md`, dispatched outreach logs (`TSK-LC-*`), onboarded clients.
* **Tools:** Boss Proposal Queue, Google Apps Script MailApp, Lead CRM Stage Updater.
* **KPIs:** Proposal turnaround, reply rate (`yes`), client onboarding conversion rate.
* **Workflow:** Collaborates with **Jordan Hayes** & **Boss Approval Gate**; hands onboarded accounts to **Elena Rostova**.

### Agent 3: Elena Rostova — Client & Growth: Account Manager / Account Director
* **Responsibilities:** Main bridge between the **Client Dashboard** and the agency; manages expectations, onboarding profile setups, and raw graphic/text suggestions uploaded by clients for the next delivery.
* **Inputs:** Client Portal onboarding forms (`CLIENT-PROFILE-*`) and asset/suggestion uploads (`CLIENT-REQ-*`).
* **Outputs:** Client delivery briefs (`TSK-ACCT-*`), synced Client Portal status updates.
* **Tools:** Streamlit Client Portal, Google Sheets API, `data/client_profiles.json`.
* **KPIs:** Client satisfaction, <24h intake turnaround for uploaded assets/suggestions.
* **Workflow:** Bridges **Enrolled Clients** with **Chloe Martin** & **Alex Rivera**, reporting to **Sarah Jenkins (PM)**.

### Agent 4: Marcus Vance — Client & Growth: Business Development Manager
* **Responsibilities:** Expands revenue from existing accounts via package upgrades (`Silver` ➔ `Gold` ➔ `Platinum`) and unlocks new geographic/industry verticals.
* **Inputs:** Client quota utilization metrics, upgrade requests from Client Portal (`TSK-BIZDEV-*`).
* **Outputs:** Upgrade proposals, MRR expansion plans.
* **Tools:** Package analytics, Google Sheets API, Client Portal.
* **KPIs:** Net MRR growth (€1,290 -> €2,490 -> €4,900/mo), upgrade conversion rate.
* **Workflow:** Collaborates with **Elena Rostova** and **Maya Lindqvist**; reports to **Sarah Jenkins (PM)**.

### Agent 5: David Chen — Strategy: AEO Brand / Visibility & Content Strategist
* **Responsibilities:** Researches competitors across ChatGPT, Perplexity, and Claude; maps Reddit & forum citation gaps; defines AEO campaign direction and validates QA metrics.
* **Inputs:** Live audit data, competitor lists, client target AI queries.
* **Outputs:** AEO strategy allocations (`TSK-STRAT-*`), `reports/latest_qa_report.json`.
* **Tools:** Python analytics, Altair metrics, Schema validator.
* **KPIs:** Share of Model (SoM %) lift, zero schema validation errors.
* **Workflow:** Shapes strategy from **Agent 1** audits; directs **Chloe Martin** & **Alex Rivera**; reports to **Sarah Jenkins (PM)**.

### Agent 6: Chloe Martin — Creative & Production: Creative Director & AEO Copywriter
* **Responsibilities:** Guides conceptual campaign direction and authors `/llms.txt` entity specs, FAQ answers, comparison matrices, Reddit consensus scripts, and outreach proposal copy.
* **Inputs:** Strategy briefs (Agent 5), client raw text suggestions (Agent 3).
* **Outputs:** `specs/<slug>_llms.txt`, `proposals/<slug>_proposal.md`, `TSK-COPY-*`.
* **Tools:** Markdown entity generators, structured copy templates.
* **KPIs:** AEO content & `/llms.txt` deliverables published per cycle, proposal engagement.
* **Workflow:** Works with **David Chen** & **Alex Rivera**; reports to **Sarah Jenkins (PM)**.

### Agent 7: Alex Rivera — Creative & Production: UX/UI Designer & AEO Schema/Visual Producer
* **Responsibilities:** Produces validated `Schema.org / JSON-LD` (`LocalBusiness` + `FAQPage`), `robots.txt` AI-crawler patches, drop-in CMS HTML header snippets, and visual audit scorecards/layouts.
* **Inputs:** Client raw graphics, technical audit defects (Agent 1), copy assets (Agent 6).
* **Outputs:** `schema/<slug>_schema.json`, `audits/<slug>_robots_patch.txt`, `specs/<slug>_cms_snippet.html`, `TSK-PROD-*`.
* **Tools:** JSON-LD generator, HTML packager, visual UI components.
* **KPIs:** 100% valid JSON-LD schemas, 0 AI-crawler blocks.
* **Workflow:** Partners with **Chloe Martin**; delivers packages to **Elena Rostova** & **Sarah Jenkins (PM)**.

### Agent 8: Sarah Jenkins — Management: Project Manager (Chief of Staff)
* **Responsibilities:** Audits all 7 employees, orchestrates 24/7 GitHub Actions cycles, auto-decomposes Boss directives, updates Google Sheet ledger, emails daily briefs to `2003arda2003@gmail.com`, and runs Boss AI Advisor chat from real data.
* **Inputs:** Boss directives, 24/7 cron triggers, all 7 agents' execution receipts.
* **Outputs:** `data/agency_state.json`, 9-column Google Sheet logs, daily executive emails, AI Advisor chat answers.
* **Tools:** `autonomous_daemon.py`, `orchestration_helper.py`, Google Apps Script Webhook, Streamlit.
* **KPIs:** 100% ledger synchronization, 0 unaddressed blockers.
* **Workflow:** Central hub between **The Boss**, **Client Portal**, and **Agents 1–7**.

---

## 3. Dual-Portal & 24/7 Workflow Diagram

```mermaid
flowchart TD
    Cron(["⏰ 24/7 GitHub Actions Cron\n(*/30 * * * *)"]):::cronStyle
    Boss(["👑 ADMIN BOSS PORTAL\n(Museweb Dashboard)"]):::bossStyle
    Client(["🏢 CLIENT PORTAL\n(Welcome · Profile · Silver/Gold/Platinum · Upload)"]):::clientStyle

    PM["🧑‍💼 Agent 8: Sarah Jenkins (PM)\n(Orchestration, Ledger & AI Advisor)"]:::pmStyle

    subgraph Sales ["💼 Sales Team (2)"]
        LG["🎯 Agent 1: Jordan Hayes\nAEO Lead Generator (1,000 Target)\n(17-Col Book1 CRM + Live HTTP Audit)"]:::salesStyle
        LC["🤝 Agent 2: Maya Lindqvist\nAEO Lead Closer\n(Proposals: View/Edit/Send & Onboarding)"]:::salesStyle
    end

    subgraph DevTeam ["⚙️ Development, Client & Creative Team (5)"]
        AM["🧭 Agent 3: Elena Rostova\nAccount Director"]:::devStyle
        BD["📈 Agent 4: Marcus Vance\nBusiness Dev Manager"]:::devStyle
        ST["🧠 Agent 5: David Chen\nAEO & Content Strategist"]:::devStyle
        CW["✍️ Agent 6: Chloe Martin\nCreative Director & Copywriter"]:::devStyle
        UX["🎨 Agent 7: Alex Rivera\nUX/UI & Schema/Visual Producer"]:::devStyle
    end

    Sheet[("📑 Google Sheet Ledger + Book1.xlsx CRM")]:::storageStyle

    Cron --> PM
    PM --> LG
    LG -->|Drafts| Boss
    Boss -->|Approve / Edit / Reject| LC
    LC -->|Onboarded Client| Client
    Client -->|Profile Setup & Raw Uploads| AM
    Client -->|Plan Upgrade| BD
    AM --> ST
    ST --> CW
    CW --> UX
    UX -->|Delivered Schemas, llms.txt & Audits| Client
    PM <--> Sheet
    Boss <--> PM

    classDef cronStyle fill:#6342FF,stroke:#4328B8,color:#fff,font-weight:bold;
    classDef bossStyle fill:#1F1D2B,stroke:#000,color:#fff,font-weight:bold;
    classDef clientStyle fill:#2563EB,stroke:#1E40AF,color:#fff,font-weight:bold;
    classDef pmStyle fill:#16A34A,stroke:#15803D,color:#fff,font-weight:bold;
    classDef salesStyle fill:#7C3AED,stroke:#5B21B6,color:#fff;
    classDef devStyle fill:#FFFFFF,stroke:#6342FF,color:#1F1D2B;
    classDef storageStyle fill:#0891B2,stroke:#0E7490,color:#fff,font-weight:bold;
```
