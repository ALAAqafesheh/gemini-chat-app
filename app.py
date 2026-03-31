from flask import Flask, render_template, request, jsonify
from google import genai
import os

app = Flask(__name__)

# The client reads GEMINI_API_KEY from environment variables
client = genai.Client()

# You can change this to another Gemini model if needed
MODEL_NAME = "gemini-3-flash-preview"

SYSTEM_PROMPT = (
    "أنت مساعد عربي مفيد ولبق. أجب بشكل واضح ومختصر ومفيد، "
    "وحافظ على تنسيق سهل القراءة."
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    history = data.get("history", [])

    if not user_message:
        return jsonify({"reply": "الرجاء كتابة رسالة أولاً."}), 400

    try:
        contents = []

        # Add previous conversation turns to preserve simple chat context
        for item in history:
            role = item.get("role")
            text = (item.get("text") or "").strip()
            if role in ("user", "model") and text:
                contents.append({
                    "role": role,
                    "parts": [{"text": text}]
                })

        # Add current user message
        contents.append({
            "role": "user",
            "parts": [{"text": user_message}]
        })

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7,
            }
        )

        reply_text = getattr(response, "text", None) or "لم أتمكن من توليد رد الآن."
        return jsonify({"reply": reply_text})

    except Exception as e:
        return jsonify({"reply": f"حدث خطأ أثناء الاتصال بـ Gemini API: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
