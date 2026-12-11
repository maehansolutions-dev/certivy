"""Journal views — CRUD notes + AI summarize."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from database.db import (
    save_journal_entry, get_journal_entries, delete_journal_entry,
)
from ai.llm_engine import chat_completion
from ai.prompts import JOURNAL_SUMMARIZER_PROMPT
from assets.exam_data import get_all_modules


def journal(request):
    modules = get_all_modules()
    context = {
        "modules": modules,
        "current_module_id": int(request.GET.get("module_id", 0)),
        "page": "journal",
    }
    return render(request, "journal/index.html", context)


@csrf_exempt
def api_entries(request):
    module_id = request.GET.get("module_id")
    module_id = int(module_id) if module_id else None
    entries = get_journal_entries(module_id)
    return JsonResponse({"entries": entries})


@csrf_exempt
def api_save(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    entry_id = save_journal_entry(
        data.get("module_id", 0),
        data.get("title", "Untitled"),
        data.get("content", ""),
        data.get("entry_id"),
    )
    return JsonResponse({"id": entry_id, "status": "saved"})


@csrf_exempt
def api_delete(request, entry_id):
    if request.method != "DELETE":
        return JsonResponse({"error": "DELETE required"}, status=405)
    delete_journal_entry(entry_id)
    return JsonResponse({"status": "deleted"})


@csrf_exempt
def api_summarize(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    content = data.get("content", "")
    model_key = data.get("model_key", "gemini")
    result = chat_completion(
        messages=[
            {"role": "system", "content": JOURNAL_SUMMARIZER_PROMPT},
            {"role": "user", "content": f"Summarize these notes:\n\n{content}"},
        ],
        model_key=model_key,
    )
    return JsonResponse({"summary": result["content"]})

