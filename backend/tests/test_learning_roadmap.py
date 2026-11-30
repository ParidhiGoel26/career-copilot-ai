"""Unit tests for JD-based learning roadmap."""

import pytest

from utils.learning_roadmap import (
    apply_progress_update,
    ensure_checklist,
    _normalize_prefs,
    mock_learning_roadmap,
)


def test_normalize_prefs_defaults_and_clamps():
    prefs = _normalize_prefs("bogus", 100, "wizard", "win", "  Kafka  ")
    assert prefs["weeks"] == 4
    assert prefs["hours_per_week"] == 40
    assert prefs["experience_level"] == "intermediate"
    assert prefs["goal"] == "interview_ready"
    assert prefs["focus_areas"] == "Kafka"
    assert prefs["total_hours"] == 160


def test_mock_learning_roadmap_prioritizes_jd_gaps():
    prefs = _normalize_prefs("4_weeks", 10, "intermediate", "interview_ready", "")
    resume = "Experienced Python and Flask developer."
    jd = "Looking for Python, Kafka, Docker, Redis, and System Design experience."
    roadmap = mock_learning_roadmap(resume, jd, prefs)

    assert "4-week" in roadmap["title"]
    assert roadmap["preferences"]["weeks"] == 4
    assert roadmap["phases"]
    assert roadmap["priority_skills"]
    # Python is on the resume; Kafka/Docker should surface as gaps
    joined = " ".join(roadmap["priority_skills"]).lower()
    assert "kafka" in joined or "docker" in joined
    assert all("weekly_plan" in phase for phase in roadmap["phases"])
    assert roadmap["progress"]
    assert roadmap["progress_stats"]["total"] == len(roadmap["progress"])
    assert roadmap["progress_stats"]["done"] == 0


def test_checklist_progress_persists_and_updates():
    prefs = _normalize_prefs("2_weeks", 8, "beginner", "upskill", "")
    roadmap = mock_learning_roadmap("Python", "Need Python Docker Kafka", prefs)
    task_id = next(iter(roadmap["progress"]))

    updated = apply_progress_update(roadmap, task_id, True)
    assert updated["progress"][task_id] is True
    assert updated["progress_stats"]["done"] == 1
    assert updated["progress_stats"]["remaining"] == updated["progress_stats"]["total"] - 1

    # ensure_checklist keeps existing ticks
    kept = ensure_checklist(updated)
    assert kept["progress"][task_id] is True

    # regenerating with empty keep_progress clears ticks
    cleared = ensure_checklist(updated, keep_progress={})
    assert cleared["progress"][task_id] is False
    assert cleared["progress_stats"]["done"] == 0

    with pytest.raises(KeyError):
        apply_progress_update(roadmap, "phase-999-task-0", True)
