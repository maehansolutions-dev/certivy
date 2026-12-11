"""Dashboard views — stats, quick actions, module progress."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from database.db import get_analytics_summary, get_all_progress
from assets.exam_data import get_all_modules


def dashboard(request):
    try:
        summary = get_analytics_summary()
        progress_data = get_all_progress()
    except Exception:
        summary = {
            "modules_completed": 0, "total_time_mins": 0,
            "avg_quiz_score": 0, "total_quizzes": 0,
            "total_notes": 0, "total_chats": 0,
        }
        progress_data = []

    modules = get_all_modules()
    progress_map = {p["module_id"]: p for p in progress_data}

    module_cards = []
    for m in modules:
        prog = progress_map.get(m["id"], {})
        status = prog.get("status", "not_started")
        time_spent = prog.get("time_spent_mins", 0)
        status_icon = {"not_started": "⬜", "in_progress": "🟡", "completed": "✅"}.get(status, "⬜")
        status_label = {"not_started": "Not Started", "in_progress": "In Progress", "completed": "Completed"}.get(status, "Not Started")
        module_cards.append({
            **m,
            "status": status,
            "status_icon": status_icon,
            "status_label": status_label,
            "time_spent": time_spent,
        })

    hours = summary["total_time_mins"] // 60
    mins = summary["total_time_mins"] % 60

    context = {
        "summary": summary,
        "study_time": f"{hours}h {mins}m",
        "module_cards": module_cards,
        "page": "dashboard",
    }
    return render(request, "dashboard/index.html", context)

