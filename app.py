"""
AI Irrigation Planner — Flask backend
Uses watsonx.ai REST API directly (no ibm-watsonx-ai SDK required),
so it works on Python 3.14 and above without a C compiler.
"""

import os
import time
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ── watsonx.ai config ───────────────────────────────────────────────────────
API_KEY     = os.getenv("WATSONX_API_KEY",    "ApiKey-4a722cb9-5dc6-4bfd-a3dc-9a222d6c9afc")
PROJECT_ID  = os.getenv("WATSONX_PROJECT_ID", "d3dedce7-1252-413d-8a12-e8d7314b8bb7")
WXAI_URL    = os.getenv("WATSONX_URL",        "https://us-south.ml.cloud.ibm.com")
MODEL_ID    = "ibm-granite/granite-3.3-8b-instruct"

IAM_URL     = "https://iam.cloud.ibm.com/identity/token"
INFER_URL   = f"{WXAI_URL}/ml/v1/text/generation?version=2023-05-29"

# ── token cache (simple in-process) ─────────────────────────────────────────
_token_cache: dict = {"access_token": None, "expires_at": 0.0}


def get_iam_token() -> str:
    """Fetch (or return cached) IBM Cloud IAM bearer token."""
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"] - 60:
        return _token_cache["access_token"]

    resp = requests.post(
        IAM_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "grant_type":    "urn:ibm:params:oauth:grant-type:apikey",
            "apikey":        API_KEY,
        },
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()

    _token_cache["access_token"] = payload["access_token"]
    _token_cache["expires_at"]   = now + int(payload.get("expires_in", 3600))
    return _token_cache["access_token"]


# ── prompt builder ───────────────────────────────────────────────────────────
def build_prompt(data: dict) -> str:
    return f"""<|system|>
You are an expert agronomist and precision-irrigation specialist. Your task is to produce a
clear, practical 7-day irrigation schedule based on the farm details provided by the user.

Always structure your response with these exact sections:
1. **Farm Summary** – brief recap of the inputs
2. **Water Requirements** – estimated daily water need (litres/m² or mm)
3. **7-Day Irrigation Schedule** – a day-by-day list (Day 1 through Day 7)
4. **Watering Tips** – 3-5 actionable best practices
5. **Warnings / Alerts** – any risk factors (drought, overwatering, soil issues)
<|user|>
Farm Details:
- Crop Type        : {data.get('crop_type', 'Unknown')}
- Soil Type        : {data.get('soil_type', 'Unknown')}
- Farm Area        : {data.get('farm_area', 'Unknown')} {data.get('area_unit', 'hectares')}
- Current Season   : {data.get('season', 'Unknown')}
- Location / Region: {data.get('location', 'Unknown')}
- Recent Rainfall  : {data.get('rainfall', '0')} mm (last 7 days)
- Irrigation Method: {data.get('irrigation_method', 'Unknown')}
- Water Source     : {data.get('water_source', 'None specified')}
- Additional Notes : {data.get('notes', 'None')}

Please provide a detailed, actionable irrigation schedule.
<|assistant|>
"""


# ── watsonx.ai inference ─────────────────────────────────────────────────────
def call_granite(prompt: str) -> str:
    token = get_iam_token()

    payload = {
        "model_id":   MODEL_ID,
        "project_id": PROJECT_ID,
        "input":      prompt,
        "parameters": {
            "max_new_tokens":      1200,
            "temperature":         0.3,
            "top_p":               0.9,
            "repetition_penalty":  1.1,
        },
    }

    resp = requests.post(
        INFER_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type":  "application/json",
            "Accept":        "application/json",
        },
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["results"][0]["generated_text"].strip()


# ── routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json(force=True)

        required = ["crop_type", "soil_type", "farm_area", "season", "location", "irrigation_method"]
        missing  = [f for f in required if not str(data.get(f, "")).strip()]
        if missing:
            return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

        prompt   = build_prompt(data)
        schedule = call_granite(prompt)

        return jsonify({"schedule": schedule})

    except requests.HTTPError as exc:
        detail = ""
        try:
            detail = exc.response.json()
        except Exception:
            detail = exc.response.text[:300]
        return jsonify({"error": f"watsonx.ai API error {exc.response.status_code}: {detail}"}), 502

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
