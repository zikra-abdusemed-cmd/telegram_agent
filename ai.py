import os
from google import genai
from google.genai import types

from prompts import SYSTEM_PROMPT

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# ✅ WORKING MODEL (from your available list)
MODEL = os.getenv("GEMINI_MODEL", "models/gemini-2.5-flash")


def generate_reply(conversation):

    try:
        contents = []

        # System instruction (kept same structure)
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part(text=f"System: {SYSTEM_PROMPT}")]
            )
        )

        # Conversation history
        for m in conversation[-10:]:
            role = "user" if m["role"].lower() == "user" else "model"

            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=m["text"])]
                )
            )

        print("🔵 Sending structured prompt...")

        response = client.models.generate_content(
            model=MODEL,
            contents=contents
        )

        print("🟢 RAW RESPONSE:", response)

        text = getattr(response, "text", None)

        if not text:
            return "[EMPTY RESPONSE]"

        return text.strip()

    except Exception as e:
        print("🔴 AI EXCEPTION:", repr(e))

        err = str(e)

        if "404" in err:
            return "[ERROR: Model not available in your API key]"
        if "429" in err:
            return "[ERROR: Quota exceeded]"

        return "[AI FAILED]"