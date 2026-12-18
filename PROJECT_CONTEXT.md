# AEO Vanguard Agency — Full Project Context & Runbook

This document preserves the complete design history, lecturer feedback iterations, cloud architecture, and operational runbook so any new Antigravity session can resume seamlessly.

---

## 1. Evolution & Design Decisions (Chronological)
1. **Agency Selection (Step 0 & Step 1):** Chose **Answer Engine Optimization (AEO / GEO)** over saturated Marketing/SEO/HR bots. Goal: make brands recommended and cited by ChatGPT, Google AI Overviews, Gemini, Claude, and Perplexity.
2. **Course Specification Alignment:**
   - Implemented **Boss Command Center** hosted publicly on **Streamlit Community Cloud** (`https://aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app`).
   - Built **9-column Google Sheet Ledger** (`Task ID | Timestamp | Assigned By | Agent Name | Task Description | Priority | Status | Output / Result Link | Completion Time`) via Google Apps Script (`doGet` + `doPost`).
   - Added automated daily executive email digests to `2003arda2003@gmail.com`.
3. **24/7 Cloud Automation Upgrade:**
   - Added `.github/workflows/autonomous_agency_24x7.yml` running every 30 minutes (`*/30 * * * *`).
   - Expanded discovery from Riga-only to **all of Latvia** (`12 cities × 18 categories = 216 OpenStreetMap Nominatim queries` + 30-business verified directory) at **5 leads/cycle** (`--leads 5`).
   - As of `2026-12-18 10:18:59 UTC` (Cycle #36), the 24/7 bot has autonomously audited **66 / 1,000** Latvian businesses and generated **264** technical artifacts (`avg_aeo_score: 45.2`).
4. **Lecturer Feedback Integration (`image.png` + `Book1.xlsx` + Dual Portal):**
   - **Visual Style (`image.png`):** Switched to Museweb light SaaS aesthetic (`#F7F6FB` canvas, `#FFFFFF` cards, `#6342FF` purple accent, glowing orb hero, Altair trend + donut charts).
   - **17-Column Lead CRM (`Book1.xlsx`):** `autonomous_daemon.py` scrapes live HTML for `email`, `phone`, `fb acc`, `insta acc`, `x acc`, `reddit`, constructs `google map` links, scores AEO readiness (0–100), assigns package tier (`Silver` / `Gold` / `Platinum`), and exports `Book1_AEO_Leads.xlsx` via `openpyxl`.
   - **8-Employee Mapping:** Adapted lecturer's 8-role marketing template 1-to-1 to AEO (2 Sales, 5 Dev/Client/Strategy/Creative, 1 PM).
   - **Dual-Portal Architecture:**
     - **Admin / Boss Portal (`boss`/`aeo2026`, `lecturer`/`gradeA`):** Dashboard, AEO Studio, 1,000-Lead CRM, Proposals (`View / Edit / Send / Reject`), 8 Agents (`Doing` & `Done`) + Live Task Board + PM Auto-Decompose, Client Requests, Real-Data AI Advisor Chat.
     - **Client Portal (`client`/`client2026`, `neiburgs`/`gold2026`):** My AEO Dashboard (schemas, `/llms.txt` & FAQ content, citations, Share of Model %), Welcome & Profile Setup, My Profile & Package (`Silver €1,290` / `Gold €2,490` / `Platinum €4,900` + Upgrade Request), and Upload Raw Graphics & Text Suggestions.
5. **Interactive 5-Service AEO Studio (`aeo_studio.py`):**
   - Added interactive tabs inside both Boss and Client portals covering all 5 core AEO services:
     1. Multi-LLM AI Visibility Audits (5 engines)
     2. Answer-First Content Architecture (3 question clusters + comparison guide + `.md`/`.html` exports)
     3. Technical & Schema Optimization (live HTTP scan + `Organization`/`LocalBusiness`/`Service`/`FAQPage` JSON-LD + `/llms.txt` + `robots.txt`)
     4. Entity & Digital PR Building (live Wikidata check + editable Reddit & Press PR kit)
     5. Citation & Referral Tracking (interactive AI referral buttons, Hallucination Guard fixes, JS tracker snippet)
6. **Synchronized Deliverables:**
   - GitHub Repo docs (`AEO_AGENCY_BLUEPRINT.md`, `AGENCY_PLAN.md`, `STEP0_AGENCY_PROPOSAL.md`, `README.md`, `.installed.json`).
   - Updated Google Slides Deck (`1qkmyP-wdI_YABqgsP8VopG_XeKVRxtu8sgV-kNLIMSw`, 7 slides visually verified).

---

## 2. Google Apps Script Contract (Deployed on Sheet `1gg-cqQ1Fctq1Cmq1PFBdkBdMntjxho6NtMOg9IJhk2E`)
- **POST (`doPost`):** Expects JSON `{task_id, timestamp, assigned_by, agent_name, task_description, priority, status, output_link, completion_time, send_email, report_date}`. Appends a 9-column row and dispatches HTML email to `2003arda2003@gmail.com` via `MailApp.sendEmail` when `send_email === true`.
- **GET (`doGet`):** Returns JSON array of all rows keyed by the 9 header names.
- **Row Prefix Conventions Used by Dashboard & Daemon:**
  - `TSK-*` — Standard agent task displayed on Live Task Board & Reports
  - `DECISION-<draft_id>` — Boss Approve / Edit / Reject decision on outreach drafts
  - `LEAD-STATUS-<number>` — Lead Closer `response` & `onboarding` updates
  - `CLIENT-REQ-<id>` — Client Portal raw asset / text suggestion submissions
  - `CLIENT-PROFILE-<client_id>` — Client onboarding profile edits

---

## 3. Local Development & Verification Commands

```bash
cd /Users/ardatekin/aeo-agency

# 1. Always sync 24/7 bot commits first
git pull --rebase origin main

# 2. Syntax check all Python modules
.venv/bin/python3 -m py_compile app.py aeo_studio.py autonomous_daemon.py orchestration_helper.py

# 3. Run 1 autonomous Latvia discovery cycle locally without triggering email
.venv/bin/python3 autonomous_daemon.py --leads 1 --no-email

# 4. Launch local Streamlit server
.venv/bin/streamlit run app.py
```

### Related External Tools
- **Google Slides CLI:** `gslides readonly read 1qkmyP-wdI_YABqgsP8VopG_XeKVRxtu8sgV-kNLIMSw`
- **Google Sheet URL:** `https://docs.google.com/spreadsheets/d/1gg-cqQ1Fctq1Cmq1PFBdkBdMntjxho6NtMOg9IJhk2E/edit?usp=sharing`
