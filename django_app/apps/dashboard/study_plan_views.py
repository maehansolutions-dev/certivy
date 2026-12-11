"""Study Plan — 10-day roadmap with progress tracking."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from database.db import get_all_progress, update_progress
from assets.exam_data import get_all_modules


def study_plan(request):
    modules = get_all_modules()
    progress_data = get_all_progress()
    progress_map = {p["module_id"]: p for p in progress_data}

    module_cards = []
    completed_count = 0
    for m in modules:
        prog = progress_map.get(m["id"], {})
        status = prog.get("status", "not_started")
        time_spent = prog.get("time_spent_mins", 0)
        if status == "completed":
            completed_count += 1
        module_cards.append({
            **m,
            "status": status,
            "time_spent": time_spent,
        })

    context = {
        "modules": module_cards,
        "completed_count": completed_count,
        "total_modules": len(modules),
        "progress_pct": int((completed_count / len(modules)) * 100),
        "page": "study_plan",
    }
    return render(request, "dashboard/study_plan.html", context)


@csrf_exempt
def api_update_progress(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    update_progress(
        data.get("module_id"),
        status=data.get("status"),
        add_time_mins=data.get("add_time_mins", 0),
    )
    return JsonResponse({"status": "updated"})

