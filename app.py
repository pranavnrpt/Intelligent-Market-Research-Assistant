"""
InsightIQ — Flask backend
Proxies prompts to Google Gemini and returns AI market research answers.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os
from dotenv import load_dotenv

# ── Load environment variables from .env ──────────────────────────────
load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)  # Allow requests from browser HTML pages

# ── Configure Gemini client ───────────────────────────────────────────
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_INSTRUCTION = (
    "You are InsightIQ, an intelligent market research assistant. "
    "Provide concise, well-structured market intelligence with key facts, "
    "trends, and actionable insights. Use bullet points where helpful. "
    "Always cite confidence levels (High/Medium/Low) for key claims."
)


# ── Serve index.html at / ─────────────────────────────────────────────
@app.route("/")
def home():
    return app.send_static_file("index.html")


# ── API: POST /api/research ───────────────────────────────────────────
@app.route("/api/research", methods=["POST"])
def research():
    data   = request.get_json(silent=True) or {}
    prompt = (data.get("prompt") or "").strip()

    if not prompt:
        return jsonify({"error": "prompt is required"}), 400

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt,
            config={"system_instruction": SYSTEM_INSTRUCTION},
        )
        answer = response.text or "(No response generated)"
        return jsonify({"answer": answer, "model": "gemini-2.0-flash-lite"})

    except Exception as e:
        print(f"Gemini error: {e}")
        return jsonify({"error": str(e)}), 500


# ── Run ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    host  = os.getenv("HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    print(f"\n✅  InsightIQ Flask backend running at http://localhost:{port}")
    print(f"   Open: http://localhost:{port}/index.html\n")
    app.run(host=host, port=port, debug=debug)
