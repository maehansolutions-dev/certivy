"""Voice Bot views — STT and TTS endpoints."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from ai.voice import transcribe_audio, text_to_speech
from assets.exam_data import get_all_modules


def voice_bot(request):
    modules = get_all_modules()
    context = {
        "modules": modules,
        "current_module_id": int(request.GET.get("module_id", 1)),
        "page": "voice",
    }
    return render(request, "voice/index.html", context)


@csrf_exempt
def api_stt(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    if "audio" not in request.FILES:
        return JsonResponse({"error": "No audio file"}, status=400)
    audio_bytes = request.FILES["audio"].read()
    text = transcribe_audio(audio_bytes)
    return JsonResponse({"text": text})


@csrf_exempt
def api_tts(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body)
    text = data.get("text", "")
    if not text:
        return JsonResponse({"error": "Text required"}, status=400)

    result = text_to_speech(text)
    audio_bytes, mime_type = result if isinstance(result, tuple) else (result, "audio/mp3")

    if audio_bytes:
        return HttpResponse(audio_bytes, content_type=mime_type)
    return JsonResponse({"error": "TTS failed"}, status=500)

