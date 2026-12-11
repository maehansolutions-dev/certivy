"""WebSocket consumer for streaming AI chat."""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from channels.generic.websocket import AsyncWebsocketConsumer
from database.db import save_chat_message, get_chat_history, update_progress
from ai.prompts import TUTOR_SYSTEM_PROMPT
from assets.exam_data import get_module_context
import asyncio


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        user_message = data.get("message", "").strip()
        module_id = int(data.get("module_id", 1))
        model_key = data.get("model_key", "gemini")

        if not user_message:
            return

        # Run blocking DB + AI calls in a thread pool
        loop = asyncio.get_event_loop()

        # Build messages
        def build_and_send():
            module_context = get_module_context(module_id)
            history = get_chat_history(module_id, limit=20)
            messages = [
                {"role": "system", "content": TUTOR_SYSTEM_PROMPT + "\n\n" + module_context}
            ]
            for h in history:
                if h["role"] in ("user", "assistant"):
                    messages.append({"role": h["role"], "content": h["content"]})
            messages.append({"role": "user", "content": user_message})

            save_chat_message(module_id, "user", user_message, "")

            from ai.llm_engine import chat_completion
            result = chat_completion(messages, model_key=model_key)

            save_chat_message(module_id, "assistant", result["content"], result["model_used"])
            update_progress(module_id, status="in_progress", add_time_mins=1)
            return result

        result = await loop.run_in_executor(None, build_and_send)

        # Simulate word-by-word streaming for UX
        words = result["content"].split(" ")
        for i, word in enumerate(words):
            chunk = word + (" " if i < len(words) - 1 else "")
            await self.send(json.dumps({
                "type": "token",
                "token": chunk,
                "done": False,
            }))
            await asyncio.sleep(0.015)  # 15ms between words

        # Send done signal
        await self.send(json.dumps({
            "type": "done",
            "model_used": result["model_used"],
            "done": True,
        }))

