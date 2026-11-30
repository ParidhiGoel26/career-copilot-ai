"""JD-based learning roadmap generator."""

from __future__ import annotations

import json
import math
import re

from utils.llm_config import get_model


def _normalize_prefs(
    time_period: str,
    hours_per_week: int,
    experience_level: str,
    goal: str,
    focus_areas: str = "",
) -> dict:
    period = (time_period or "4_weeks").strip().lower()
    period_weeks = {
        "2_weeks": 2,
        "4_weeks": 4,
        "6_weeks": 6,
        "8_weeks": 8,
        "12_weeks": 12,
    }.get(period, 4)
    hours = max(3, min(40, int(hours_per_week or 10)))
    level = (experience_level or "intermediate").strip().lower()
    if level not in ("beginner", "intermediate", "advanced"):
        level = "intermediate"
    goal_key = (goal or "interview_ready").strip().lower()
    if goal_key not in ("interview_ready", "offer_ready", "upskill", "career_switch"):
        goal_key = "interview_ready"
    focus = (focus_areas or "").strip()[:300]
    return {
        "time_period": period,
        "weeks": period_weeks,
        "hours_per_week": hours,
        "total_hours": hours * period_weeks,
        "experience_level": level,
        "goal": goal_key,
        "focus_areas": focus,
    }


def checklist_task_ids(roadmap: dict) -> list[str]:
    """Stable IDs for every trackable item on a roadmap."""
    ids: list[str] = []
    for pi, phase in enumerate(roadmap.get("phases") or []):
        for ti, _ in enumerate(phase.get("weekly_plan") or []):
            ids.append(f"phase-{pi}-task-{ti}")
        if phase.get("milestone"):
            ids.append(f"phase-{pi}-milestone")
    for hi, _ in enumerate(roadmap.get("weekly_habits") or []):
        ids.append(f"habit-{hi}")
    for ci, _ in enumerate(roadmap.get("checkpoints") or []):
        ids.append(f"checkpoint-{ci}")
    return ids


def ensure_checklist(roadmap: dict, keep_progress: dict | None = None) -> dict:
    """Attach progress map + stats. New roadmaps start unchecked; regenerates reset."""
    if not isinstance(roadmap, dict):
        return roadmap
    valid = set(checklist_task_ids(roadmap))
    previous = keep_progress if isinstance(keep_progress, dict) else (roadmap.get("progress") or {})
    progress = {tid: bool(previous.get(tid)) for tid in valid}
    roadmap["progress"] = progress
    roadmap["progress_stats"] = progress_stats(progress)
    return roadmap


def progress_stats(progress: dict) -> dict:
    total = len(progress) if isinstance(progress, dict) else 0
    done = sum(1 for v in (progress or {}).values() if v) if total else 0
    pct = int(round((done / total) * 100)) if total else 0
    return {"total": total, "done": done, "remaining": max(0, total - done), "percent": pct}


def apply_progress_update(roadmap: dict, task_id: str, done: bool) -> dict:
    """Toggle one checklist item and refresh stats."""
    roadmap = ensure_checklist(roadmap)
    tid = (task_id or "").strip()
    if tid not in roadmap["progress"]:
        raise KeyError(f"Unknown task id: {tid}")
    roadmap["progress"][tid] = bool(done)
    roadmap["progress_stats"] = progress_stats(roadmap["progress"])
    return roadmap


def mock_learning_roadmap(resume_text: str, job_description: str, prefs: dict) -> dict:
    """Demo roadmap without calling the LLM."""
    jd = job_description or ""
    skills = re.findall(
        r"\b(?:Python|Java|JavaScript|TypeScript|React|Node\.js|AWS|Docker|"
        r"Kubernetes|SQL|Postgres|Kafka|Redis|System Design|Flask|Django|"
        r"Go|C\+\+|CI/CD|Linux|GraphQL|MongoDB)\b",
        jd,
        re.IGNORECASE,
    )
    skills = list(dict.fromkeys(s if s.isupper() or "." in s else s.title() for s in skills))
    resume_lower = (resume_text or "").lower()
    missing = [s for s in skills if s.lower() not in resume_lower][:6]
    if not missing:
        missing = ["System Design", "Docker", "AWS", "SQL", "Behavioral interviews"]

    weeks = prefs["weeks"]
    hours = prefs["hours_per_week"]
    phases = []
    # Split into up to 4 phases across the timeline
    phase_count = min(4, weeks)
    week_cursor = 1
    for i in range(phase_count):
        remaining = phase_count - i
        span = max(1, math.ceil((weeks - week_cursor + 1) / remaining))
        end = min(weeks, week_cursor + span - 1)
        skill = missing[i % len(missing)]
        phases.append(
            {
                "name": f"Phase {i + 1}: {skill}",
                "weeks": f"Week {week_cursor}–{end}" if end > week_cursor else f"Week {week_cursor}",
                "focus": f"Build confidence in {skill} for the target JD.",
                "skills": [skill] + ([missing[(i + 1) % len(missing)]] if len(missing) > 1 else []),
                "weekly_plan": [
                    f"{max(1, hours // 3)}h — Learn core concepts for {skill} (docs / course notes)",
                    f"{max(1, hours // 3)}h — Hands-on mini project or lab using {skill}",
                    f"{max(1, hours - 2 * (hours // 3))}h — Practice questions / mock explanation out loud",
                ],
                "milestone": f"Explain {skill} clearly and show one small demo tied to the JD.",
            }
        )
        week_cursor = end + 1
        if week_cursor > weeks:
            break

    goal_labels = {
        "interview_ready": "become interview-ready for this JD",
        "offer_ready": "maximize offer odds for this role family",
        "upskill": "close skill gaps against this JD",
        "career_switch": "transition toward this role using a structured plan",
    }

    roadmap = {
        "title": f"{weeks}-week learning roadmap",
        "summary": (
            f"A practical plan to {goal_labels.get(prefs['goal'], 'prepare')} "
            f"at ~{hours} hours/week ({prefs['total_hours']} hours total). "
            f"Prioritized gaps: {', '.join(missing[:4])}."
        ),
        "preferences": prefs,
        "priority_skills": missing[:8],
        "phases": phases,
        "weekly_habits": [
            "End each week with a 20-minute written summary of what you learned.",
            "Keep one GitHub commit trail for projects mentioned in the plan.",
            "Do one timed mock answer (voice or typed) on Friday.",
        ],
        "resources": [
            {"skill": missing[0], "suggestion": "Official docs + one focused tutorial; build a tiny demo."},
            {"skill": missing[min(1, len(missing) - 1)], "suggestion": "Practice 5–8 interview questions and explain aloud."},
            {"skill": "Behavioral", "suggestion": "Prepare 4 STAR stories mapped to JD responsibilities."},
        ],
        "checkpoints": [
            {"when": f"End of week {max(1, weeks // 2)}", "check": "Re-run Analysis and compare skill gap / readiness."},
            {"when": f"End of week {weeks}", "check": "Do a full Interview Prep session against this JD."},
        ],
    }
    return ensure_checklist(roadmap)


def generate_learning_roadmap(client, resume_text: str, job_description: str, prefs: dict) -> dict:
    prefs = _normalize_prefs(
        prefs.get("time_period", "4_weeks"),
        prefs.get("hours_per_week", 10),
        prefs.get("experience_level", "intermediate"),
        prefs.get("goal", "interview_ready"),
        prefs.get("focus_areas", ""),
    )

    prompt = f"""You are a career coach creating a realistic learning roadmap for a candidate targeting a specific job.

Return ONLY valid JSON with this exact structure:
{{
  "title": "<short roadmap title including duration>",
  "summary": "<2-3 sentences: overall plan and why these priorities>",
  "priority_skills": ["<skill1>", "... up to 8 JD-aligned gaps>"],
  "phases": [
    {{
      "name": "<phase name>",
      "weeks": "<e.g. Week 1-2>",
      "focus": "<what this phase achieves>",
      "skills": ["<skills in this phase>"],
      "weekly_plan": ["<concrete task with hours or outcomes>", "... 3-5 items>"],
      "milestone": "<how they know the phase is done>"
    }}
  ],
  "weekly_habits": ["<habit1>", "<habit2>", "<habit3>"],
  "resources": [
    {{"skill": "<skill>", "suggestion": "<specific free/practical learning suggestion>"}}
  ],
  "checkpoints": [
    {{"when": "<timing>", "check": "<what to evaluate>"}}
  ]
}}

Constraints:
- Timeline: {prefs['weeks']} weeks, ~{prefs['hours_per_week']} hours/week ({prefs['total_hours']} total hours).
- Candidate level: {prefs['experience_level']}.
- Goal: {prefs['goal']}.
- Extra focus from candidate: {prefs['focus_areas'] or "none specified"}.
- Base priorities on the JD vs resume gaps (missing/weak skills). Do not invent irrelevant stacks.
- Be concrete and realistic for the hours available. Prefer projects + interview practice over endless courses.
- 3-5 phases max, covering the full {prefs['weeks']} weeks.

Job Description:
{job_description}

Resume:
{resume_text}
"""

    response = client.chat.completions.create(
        model=get_model(),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    data = json.loads(response.choices[0].message.content)

    roadmap = {
        "title": data.get("title") or f"{prefs['weeks']}-week learning roadmap",
        "summary": data.get("summary") or "",
        "preferences": prefs,
        "priority_skills": data.get("priority_skills") or [],
        "phases": data.get("phases") or [],
        "weekly_habits": data.get("weekly_habits") or [],
        "resources": data.get("resources") or [],
        "checkpoints": data.get("checkpoints") or [],
    }
    return ensure_checklist(roadmap)
