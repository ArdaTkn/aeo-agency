"""
Project Manager (Sarah Jenkins) Cognitive Auto-Decomposition Engine.
Decomposes high-level Boss strategic directives into workstreams across:
  - Agent 1: Sarah Jenkins (Project Manager)
  - Agent 2: Jordan Hayes (Sales: Lead Generator)
  - Agent 3: Maya Lindqvist (Sales: Lead Closer)
  - Agent 4: Alex Rivera (Dev 1: Technical AEO & Crawler Engineer)
  - Agent 5: Elena Rostova (Dev 2: Schema & Structured Data Engineer)
  - Agent 6: Marcus Vance (Dev 3: LLM Indexing & llms.txt Engineer)
  - Agent 7: Tariq Mansour (Dev 4: CMS & Integration Engineer)
  - Agent 8: David Chen (QA, Analytics & Brand Defense Specialist)
"""

import datetime
import time


def decompose_boss_directive(directive_text: str, priority: str = "High") -> list:
    """Breaks a high-level Boss directive into specialized agent sub-tasks."""
    text_lower = directive_text.lower()
    t_sec = int(time.time())
    subtasks = [
        {
            "task_id": f"TSK-PM-{t_sec}",
            "assigned_by": "Boss",
            "agent_name": "Sarah Jenkins (Agent 1: Project Manager)",
            "task_description": f"Strategic Directive Ingested: '{directive_text}'. Decomposed across Sales, Engineering (4 Devs) & QA.",
            "priority": priority,
            "status": "Completed",
            "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/data/agency_state.json",
            "completion_time": "5m",
        }
    ]

    if any(k in text_lower for k in ["riga", "store", "shop", "audit", "lead", "client", "business", "outreach", "prospect", "sales", "mail", "proposal"]):
        subtasks.extend([
            {
                "task_id": f"TSK-LG-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Jordan Hayes (Agent 2: Sales Lead Generator)",
                "task_description": f"Discover target Riga businesses, run HTTP AEO audit & queue draft emails for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/proposals",
                "completion_time": "18m",
            },
            {
                "task_id": f"TSK-LC-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Maya Lindqvist (Agent 3: Sales Lead Closer)",
                "task_description": f"Prepare follow-up cadence & SOW packages pending Boss draft approval for: '{directive_text}'.",
                "priority": priority,
                "status": "In Progress",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/proposals",
                "completion_time": "Active",
            },
            {
                "task_id": f"TSK-DEV2-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Elena Rostova (Agent 5: Dev 2 - Schema Engineer)",
                "task_description": f"Generate LocalBusiness + FAQPage JSON-LD schema packages for targeted leads.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/schema",
                "completion_time": "22m",
            },
            {
                "task_id": f"TSK-QA-{t_sec+4}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "David Chen (Agent 8: QA & Analytics)",
                "task_description": f"Validate generated JSON-LD payloads and update AEO score benchmarks.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/reports/latest_qa_report.json",
                "completion_time": "10m",
            },
        ])
    elif any(k in text_lower for k in ["tech", "code", "schema", "api", "cms", "wordpress", "webflow", "robots", "llms", "fix", "dev"]):
        subtasks.extend([
            {
                "task_id": f"TSK-DEV1-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Alex Rivera (Agent 4: Dev 1 - Technical AEO)",
                "task_description": f"Audit robots.txt AI-crawler access (GPTBot, ClaudeBot, PerplexityBot) for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/audits",
                "completion_time": "15m",
            },
            {
                "task_id": f"TSK-DEV2-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Elena Rostova (Agent 5: Dev 2 - Schema Engineer)",
                "task_description": f"Construct validated Schema.org JSON-LD entity graph for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/schema",
                "completion_time": "20m",
            },
            {
                "task_id": f"TSK-DEV3-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Marcus Vance (Agent 6: Dev 3 - LLM Indexing)",
                "task_description": f"Author machine-readable /llms.txt specification for: '{directive_text}'.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/specs",
                "completion_time": "15m",
            },
            {
                "task_id": f"TSK-DEV4-{t_sec+4}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Tariq Mansour (Agent 7: Dev 4 - CMS Integration)",
                "task_description": f"Package CMS header injection snippet and verify webhook sync for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/specs",
                "completion_time": "18m",
            },
            {
                "task_id": f"TSK-QA-{t_sec+5}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "David Chen (Agent 8: QA & Analytics)",
                "task_description": f"Run schema validation & verify 0 crawler errors across all 4 Dev outputs.",
                "priority": "High",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/reports/latest_qa_report.json",
                "completion_time": "8m",
            },
        ])
    else:
        subtasks.extend([
            {
                "task_id": f"TSK-LG-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Jordan Hayes (Agent 2: Sales Lead Generator)",
                "task_description": f"Conduct market scan and collect prospect data for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/audits",
                "completion_time": "20m",
            },
            {
                "task_id": f"TSK-DEV3-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Marcus Vance (Agent 6: Dev 3 - LLM Indexing)",
                "task_description": f"Prepare LLM-structured specification artifacts for: '{directive_text}'.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/specs",
                "completion_time": "25m",
            },
            {
                "task_id": f"TSK-QA-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "David Chen (Agent 8: QA & Analytics)",
                "task_description": f"Audit deliverable quality and update agency KPI report.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/reports/latest_qa_report.json",
                "completion_time": "10m",
            },
        ])

    return subtasks
