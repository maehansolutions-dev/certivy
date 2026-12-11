"""AI Tutor views — chat with DP_Bot via WebSocket + REST fallback."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from database.db import (
    save_chat_message, get_chat_history,
    update_progress, clear_chat_history,
)
from ai.llm_engine import chat_completion
from ai.prompts import TUTOR_SYSTEM_PROMPT
from assets.exam_data import get_all_modules, get_module_context


def tutor(request):
    modules = get_all_modules()
    module_id = int(request.GET.get("module_id", 1))
    model_key = request.GET.get("model", "gemini")

    # Load chat history from DB
    history = get_chat_history(module_id, limit=50)

    context = {
        "modules": modules,
        "current_module_id": module_id,
        "model_key": model_key,
        "history": history,
        "page": "tutor",
    }
    return render(request, "tutor/index.html", context)


@csrf_exempt
@require_POST
def api_chat(request):
    data = json.loads(request.body)
    user_message = data.get("message", "").strip()
    module_id = int(data.get("module_id", 1))
    model_key = data.get("model_key", "gemini")

    if not user_message:
        return JsonResponse({"error": "Message required"}, status=400)

    module_context = get_module_context(module_id)
    history = get_chat_history(module_id, limit=20)

    messages = [{"role": "system", "content": TUTOR_SYSTEM_PROMPT + "\n\n" + module_context}]
    for h in history:
        if h["role"] in ("user", "assistant"):
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": user_message})

    save_chat_message(module_id, "user", user_message, "")
    result = chat_completion(messages, model_key=model_key)
    save_chat_message(module_id, "assistant", result["content"], result["model_used"])
    update_progress(module_id, status="in_progress", add_time_mins=1)

    return JsonResponse({
        "response": result["content"],
        "model_used": result["model_used"],
    })


@csrf_exempt
@require_POST
def api_clear_history(request):
    data = json.loads(request.body)
    module_id = int(data.get("module_id", 1))
    clear_chat_history(module_id)
    return JsonResponse({"status": "cleared"})

