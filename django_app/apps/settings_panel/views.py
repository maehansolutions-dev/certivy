"""Settings views — API keys, model config, data management."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from ai.llm_engine import check_api_keys, MODELS


def settings_view(request):
    key_status = check_api_keys()
    context = {
        "key_status": key_status,
        "models": MODELS,
        "page": "settings",
    }
    return render(request, "settings_panel/index.html", context)


def api_health(request):
    key_status = check_api_keys()
    return JsonResponse({"status": "ok", "api_keys": key_status})


@csrf_exempt
def api_save_keys(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    if "gemini" in data:
        os.environ["GEMINI_API_KEY"] = data["gemini"]
    if "groq" in data:
        os.environ["GROQ_API_KEY"] = data["groq"]
    return JsonResponse({"status": "saved", "keys": check_api_keys()})


@csrf_exempt
def api_reset(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    target = data.get("target", "")

    from database.db import get_connection
    with get_connection() as conn:
        if target == "progress":
            conn.execute("DELETE FROM study_progress")
        elif target == "quizzes":
            conn.execute("DELETE FROM quiz_results")
            conn.execute("DELETE FROM user_weaknesses")
        elif target == "chat":
            conn.execute("DELETE FROM chat_history")
        else:
            return JsonResponse({"error": "Invalid target"}, status=400)

    return JsonResponse({"status": "reset", "target": target})

