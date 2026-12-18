# AEO Vanguard Agency — Antigravity Workspace Rules (`AGENTS.md`)

This file is automatically loaded when `/Users/ardatekin/aeo-agency` is opened in Antigravity so full project context is never lost.

---

## 1. Project Identity & User Preferences
- **Project:** Group 7 — **AEO Vanguard Agency** (Autonomous 24/7 Answer Engine Optimization / GEO Agency, built on the `ai-employees` course framework).
- **Team Members:** Arda Tekin, Aybars Altınyay, Ilkin Ege Kesen.
- **Language Rule:** Communicate with the user in **Turkish**; write all UI copy, code, documentation, CRM data, and slides in **English** unless explicitly asked otherwise.
- **UI Aesthetic:** Museweb light SaaS style (`#F7F6FB` canvas, `#FFFFFF` rounded cards, `#6342FF` purple accent, Altair charts). Never revert to dark mode or remove the `.block-container` `padding-top: 4.2rem !important` header-overlap fix in `app.py`.

---

## 2. Live Endpoints & Credentials (Never Hardcode Secrets Outside Existing Public Demo Config)
- **Live Dual-Portal Dashboard (Streamlit Cloud):** `https://aeo-agency-6uqkgtbaouezkakkartyzy.streamlit.app`
  - **Boss / Admin Login:** `boss` / `aeo2026` *(or Lecturer: `lecturer` / `gradeA`)*
  - **Client Login:** `client` / `client2026` *(or `neiburgs` / `gold2026`)*
- **GitHub Repository:** `https://github.com/ArdaTkn/aeo-agency` (`main` branch)
- **Live Google Sheet Ledger (9 columns):** `https://docs.google.com/spreadsheets/d/1gg-cqQ1Fctq1Cmq1PFBdkBdMntjxho6NtMOg9IJhk2E/edit?usp=sharing`
- **Google Apps Script Webhook (`doGet` & `doPost`):** `https://script.google.com/macros/s/AKfycbxa1x4HmY_3yuxjz71gO8J9xg5G8mIoBIAqd6UKzr6qENkBFlUaKf-b8pgMgdvGqa6Q/exec`
- **Executive Notification Email:** `2003arda2003@gmail.com`
- **Google Slides Presentation ID:** `1qkmyP-wdI_YABqgsP8VopG_XeKVRxtu8sgV-kNLIMSw`

---

## 3. Standardized 8-Employee Roster (MUST STAY CONSISTENT)
Never revert to earlier v1 roles. Always use this exact 8-agent mapping:
1. **Agent 1 — Jordan Hayes** (`Sales Team`) — *AEO Lead Generator (Target: 1,000 Leads)*
2. **Agent 2 — Maya Lindqvist** (`Sales Team`) — *AEO Lead Closer (Proposals: View / Edit / Send & Onboarding)*
3. **Agent 3 — Elena Rostova** (`Client & Growth`) — *AEO Account Manager / Account Director*
4. **Agent 4 — Marcus Vance** (`Client & Growth`) — *AEO Business Development Manager (Silver/Gold/Platinum upgrades)*
5. **Agent 5 — David Chen** (`Strategy`) — *AEO Brand / Visibility & Content Strategist*
6. **Agent 6 — Chloe Martin** (`Creative & Production`) — *Creative Director & AEO Citation Copywriter*
7. **Agent 7 — Alex Rivera** (`Creative & Production`) — *Graphic / UX/UI Designer & AEO Schema/Visual Producer*
8. **Agent 8 — Sarah Jenkins** (`Management`) — *Project Manager (Chief of Staff)*

---

## 4. Repository File Map
- **Active Core:**
  - `app.py` — Dual-portal Streamlit UI (Boss Command Center + Client Dashboard)
  - `aeo_studio.py` — Interactive 5-Service AEO Studio (Visibility Audits, Answer-First Content, Technical/Schema, Digital PR, Citation & Referral Tracking)
  - `autonomous_daemon.py` — 24/7 Latvia-wide discovery (`12 cities × 18 categories = 216 queries`, `5 leads/cycle`), live HTTP audit, 17-col CRM, artifact builder
  - `orchestration_helper.py` — PM cognitive auto-decomposition engine (`decompose_boss_directive`)
  - `.github/workflows/autonomous_agency_24x7.yml` — Cloud cron (`*/30 * * * *`) running `python3 autonomous_daemon.py --leads 5`
  - `.streamlit/config.toml` — Museweb light theme
  - `.installed.json` — `ai-employees` manifest (`v3.0.0`)
- **Documentation:** `AEO_AGENCY_BLUEPRINT.md`, `AGENCY_PLAN.md`, `STEP0_AGENCY_PROPOSAL.md`, `README.md`, `PROJECT_CONTEXT.md`
- **Live Data / Generated Artifacts (managed by 24/7 bot):** `data/` (`agency_state.json`, `leads.json`, `draft_emails.json`, `client_profiles.json`, `activity_feed.json`), `audits/`, `proposals/`, `schema/`, `specs/`, `reports/`
- **Legacy v1 Scripts (keep for history, do not wire into active app):** `pm_bridge.py`, `riga_autonomous_pipeline.py`

---

## 5. Critical Engineering & Git Rules
1. **ALWAYS `git pull --rebase origin main` before committing or pushing.** The 24/7 GitHub Actions bot commits to `main` every 30 minutes (`chore(24x7): ... [skip ci]`).
2. **NEVER overwrite `data/`, `audits/`, `proposals/`, `schema/`, `specs/`, or `reports/`** without preserving the bot's accumulated remote state.
3. **Keep `BOOK1_COLUMNS` exact** (all 17 columns matching `Book1.xlsx`: `number`, `name`, `email`, `website`, `phone`, `fb acc`, `insta acc`, `x acc`, `reddit`, `google map`, `Remark`, `AEO Score & Extra Info`, `report`, `proposal`, `ready to send`, `response`, `onboarding`).
4. **Cloud Persistence Pattern:** Streamlit Community Cloud disk is ephemeral; persistent mutations MUST post prefixed rows to Google Sheet `WEBHOOK_URL` (`TSK-*`, `DECISION-*`, `LEAD-STATUS-*`, `CLIENT-REQ-*`, `CLIENT-PROFILE-*`) and mirror locally in `st.session_state`.
5. **Email Safety:** Never send cold emails automatically to scraped businesses. Drafts go to Boss Approval Queue; verification/digest emails route only to `2003arda2003@gmail.com`.
6. **Local Testing:** Use `/Users/ardatekin/aeo-agency/.venv/bin/python3` (`py_compile` + `streamlit run app.py`).

For full architectural history, Apps Script source, and verification commands, read `PROJECT_CONTEXT.md`.
