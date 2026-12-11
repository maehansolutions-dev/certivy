"""Analytics views — performance dashboard."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse

from database.db import (
    get_analytics_summary, get_quiz_results,
    get_weaknesses, get_all_progress,
)
from assets.exam_data import get_all_modules


def analytics(request):
    modules = get_all_modules()
    context = {
        "modules": modules,
        "page": "analytics",
    }
    return render(request, "analytics/index.html", context)


def api_data(request):
    summary = get_analytics_summary()
    quiz_data = get_quiz_results()
    weakness_data = get_weaknesses()
    progress_data = get_all_progress()

    # Compute readiness score
    completed = summary.get("modules_completed", 0)
    avg_score = summary.get("avg_quiz_score", 0)
    total_quizzes = summary.get("total_quizzes", 0)
    readiness = min(100, int(
        (completed / 10 * 40) +
        (avg_score / 100 * 40) +
        (min(total_quizzes, 10) / 10 * 20)
    ))

    return JsonResponse({
        "summary": summary,
        "quizzes": quiz_data,
        "weaknesses": weakness_data,
        "progress": progress_data,
        "readiness": readiness,
    })

