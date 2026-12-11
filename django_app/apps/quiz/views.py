"""Quiz views — generate and submit adaptive MCQ quizzes."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from database.db import (
    save_quiz_result, get_quiz_results, get_weaknesses,
    save_weakness, update_progress, get_all_chat_history_for_quiz,
)
from ai.llm_engine import generate_quiz_json
from ai.prompts import QUIZ_GENERATOR_PROMPT
from assets.exam_data import get_all_modules, get_module_context


def quiz(request):
    modules = [m for m in get_all_modules() if m["id"] <= 9]
    current_module_id = int(request.GET.get("module_id", 1))

    # Previous quiz results for the module
    past_quizzes = get_quiz_results(module_id=current_module_id, quiz_type="module")[:3]

    context = {
        "modules": modules,
        "current_module_id": current_module_id,
        "past_quizzes": past_quizzes,
        "page": "quiz",
    }
    return render(request, "quiz/index.html", context)


@csrf_exempt
def api_generate(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    module_id = data.get("module_id")
    num_questions = data.get("num_questions", 10)
    quiz_type = data.get("quiz_type", "module")
    model_key = data.get("model_key", "gemini")

    if quiz_type == "final":
        context_parts = [get_module_context(m["id"]) for m in get_all_modules()]
        module_context = "\n\n".join(context_parts)
    else:
        module_context = get_module_context(module_id)

    weaknesses = get_weaknesses(module_id if quiz_type != "final" else None)
    weakness_text = ""
    if weaknesses:
        weakness_text = "\n\n## FOCUS ON THESE WEAK AREAS:\n"
        for w in weaknesses[:5]:
            weakness_text += f"- {w['topic']} (score: {w['weakness_score']})\n"

    chat_context = ""
    if module_id:
        user_msgs = get_all_chat_history_for_quiz(module_id)
        if user_msgs:
            chat_context = "\n\n## STUDENT'S QUESTIONS:\n" + "\n".join(user_msgs[-10:])

    prompt = f"""{QUIZ_GENERATOR_PROMPT}

## MODULE CONTEXT:
{module_context}
{weakness_text}
{chat_context}

Generate exactly {num_questions} MCQ questions. Return ONLY a JSON array."""

    questions = generate_quiz_json(prompt, model_key=model_key)
    return JsonResponse({"questions": questions, "count": len(questions)})


@csrf_exempt
def api_submit(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    module_id = data.get("module_id")
    quiz_type = data.get("quiz_type", "module")
    answers = data.get("answers", {})
    questions = data.get("questions", [])

    if not questions:
        return JsonResponse({"error": "Questions required"}, status=400)

    score = 0
    total = len(questions)
    wrong_topics = []

    for i, q in enumerate(questions):
        user_answer = answers.get(str(i), "")
        if user_answer == q.get("correct", ""):
            score += 1
        else:
            wrong_topics.append(q.get("topic", "unknown"))

    save_quiz_result(module_id, quiz_type, score, total, questions, wrong_topics)

    for topic in wrong_topics:
        save_weakness(module_id or 0, topic, 0.3, source=f"quiz_{quiz_type}")

    if quiz_type == "module" and module_id and total > 0:
        if (score / total) * 100 >= 70:
            update_progress(module_id, status="completed")

    return JsonResponse({
        "score": score,
        "total": total,
        "percentage": round((score / total) * 100, 1) if total > 0 else 0,
        "wrong_topics": wrong_topics,
    })

