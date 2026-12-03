"""
Project Manager (Sarah Jenkins - Agent 8) Cognitive Auto-Decomposition Engine.
Decomposes high-level Boss directives across the 8-employee AEO roster:
  - Agent 1: Jordan Hayes (Sales: AEO Lead Generator)
  - Agent 2: Maya Lindqvist (Sales: AEO Lead Closer)
  - Agent 3: Elena Rostova (Dev — Client & Growth: Account Director)
  - Agent 4: Marcus Vance (Dev — Client & Growth: Business Development Manager)
  - Agent 5: David Chen (Dev — Strategy: AEO Brand & Content Strategist)
  - Agent 6: Chloe Martin (Dev — Creative & Production: Creative Director & Copywriter)
  - Agent 7: Alex Rivera (Dev — Creative & Production: UX/UI & Schema/Visual Producer)
  - Agent 8: Sarah Jenkins (Management: Project Manager / Chief of Staff)
"""

import time


def decompose_boss_directive(directive_text: str, priority: str = "High") -> list:
    """Breaks a high-level Boss directive into specialized agent sub-tasks."""
    text_lower = directive_text.lower()
    t_sec = int(time.time())
    subtasks = [
        {
            "task_id": f"TSK-PM-{t_sec}",
            "assigned_by": "Boss",
            "agent_name": "Sarah Jenkins (Agent 8: Project Manager)",
            "task_description": f"Strategic Directive Ingested: '{directive_text}'. Decomposed across Sales, Client & Growth, Strategy & Creative Production.",
            "priority": priority,
            "status": "Completed",
            "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/data/agency_state.json",
            "completion_time": "5m",
        }
    ]

    if any(k in text_lower for k in ["riga", "lead", "shop", "store", "prospect", "sales", "outreach", "proposal", "mail", "audit"]):
        subtasks.extend([
            {
                "task_id": f"TSK-LG-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Jordan Hayes (Agent 1: AEO Lead Generator)",
                "task_description": f"Discover target businesses, populate 17-col Book1 CRM & run HTTP AEO audits for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/audits",
                "completion_time": "16m",
            },
            {
                "task_id": f"TSK-LC-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Maya Lindqvist (Agent 2: AEO Lead Closer)",
                "task_description": f"Prepare Silver/Gold/Platinum proposals in Boss Ready-to-Send queue for: '{directive_text}'.",
                "priority": priority,
                "status": "In Progress",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/proposals",
                "completion_time": "Active",
            },
            {
                "task_id": f"TSK-STRAT-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "David Chen (Agent 5: AEO Strategist)",
                "task_description": f"Benchmark ChatGPT & Perplexity citation gaps for target accounts.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/reports/latest_qa_report.json",
                "completion_time": "12m",
            },
        ])
    elif any(k in text_lower for k in ["client", "gold", "silver", "platinum", "upgrade", "upload", "graphic", "profile", "onboard"]):
        subtasks.extend([
            {
                "task_id": f"TSK-ACCT-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Elena Rostova (Agent 3: Account Director)",
                "task_description": f"Coordinate client profile expectations & next delivery brief for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/blob/main/data/client_profiles.json",
                "completion_time": "12m",
            },
            {
                "task_id": f"TSK-BIZDEV-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Marcus Vance (Agent 4: Business Dev Manager)",
                "task_description": f"Evaluate Silver/Gold/Platinum package expansion opportunity for: '{directive_text}'.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/proposals",
                "completion_time": "15m",
            },
            {
                "task_id": f"TSK-COPY-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Chloe Martin (Agent 6: Creative Director & Copywriter)",
                "task_description": f"Write high-citation FAQ & /llms.txt copy tailored to client submission.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/specs",
                "completion_time": "20m",
            },
        ])
    else:
        subtasks.extend([
            {
                "task_id": f"TSK-STRAT-{t_sec+1}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "David Chen (Agent 5: AEO Strategist)",
                "task_description": f"Research AI search competition & citation strategy for: '{directive_text}'.",
                "priority": priority,
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/audits",
                "completion_time": "18m",
            },
            {
                "task_id": f"TSK-COPY-{t_sec+2}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Chloe Martin (Agent 6: Creative Director & Copywriter)",
                "task_description": f"Author AEO knowledge copy & /llms.txt assets for: '{directive_text}'.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/specs",
                "completion_time": "22m",
            },
            {
                "task_id": f"TSK-PROD-{t_sec+3}",
                "assigned_by": "Sarah Jenkins (PM)",
                "agent_name": "Alex Rivera (Agent 7: UX/UI & Schema Producer)",
                "task_description": f"Generate validated JSON-LD schema & visual AEO scorecard for: '{directive_text}'.",
                "priority": "Medium",
                "status": "Completed",
                "output_link": "https://github.com/ArdaTkn/aeo-agency/tree/main/schema",
                "completion_time": "15m",
            },
        ])

    return subtasks
