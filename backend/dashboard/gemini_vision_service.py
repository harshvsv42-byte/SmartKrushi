import os
import json
import base64
import logging
import requests
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Ensure .env is loaded
BASE_DIR = Path(__file__).resolve().parent.parent
env_file = BASE_DIR / '.env'
if env_file.exists():
    load_dotenv(env_file, override=False)

def get_gemini_api_key():
    return os.getenv('GEMINI_API_KEY', '').strip()

# Gemini models to try (in order of preference for vision tasks)
GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]

def analyze_plant_disease_with_gemini(image_bytes, mime_type="image/jpeg", crop_name_hint=""):
    """
    Analyzes an uploaded leaf/plant image using Gemini Vision API.
    Returns structured dict with crop_name, disease_name, confidence, organic/industrial treatments, etc.
    """
    api_key = get_gemini_api_key()
    if not api_key:
        logger.warning("[Gemini Vision] No GEMINI_API_KEY found in environment.")
        return None

    # Base64 encode the image
    b64_image = base64.b64encode(image_bytes).decode('utf-8')

    prompt = f"""
You are an expert plant pathologist and agronomist specializing in Indian and Gujarat agriculture.
Analyze this plant / leaf image carefully.

User context/hint: {crop_name_hint or 'Crop image from field'}

Respond ONLY with a valid JSON object strictly matching this schema, with no markdown code fences and no extra text:
{{
  "crop_name": "Crop name in English (e.g. Cotton, Groundnut, Tomato, Wheat)",
  "crop_name_gu": "પાકનું ગુજરાતી નામ (દા.ત. કપાસ, મગફળી, ટામેટા, ઘઉં)",
  "disease_name": "Accurate disease name or Healthy Plant (e.g. Early Blight, Cotton Bacterial Blight, Powdery Mildew)",
  "disease_name_gu": "રોગનું નામ ગુજરાતીમાં (દા.ત. સુકારો, પાનનો ટપકાનો રોગ, ભૂકી છારો)",
  "confidence_score": 0.94,
  "affected_area_percent": 15,
  "ai_insight": "A comprehensive 2-3 sentence diagnosis explaining the symptoms observed, causal pathogen (fungal/bacterial/viral/pest), and urgency in English.",
  "ai_insight_gu": "ગુજરાતીમાં 2-3 વાક્યમાં રોગના લક્ષણો અને તાત્કાલિક પગલાંની સલાહ.",
  "organic_protocol": [
    "Specific organic remedy 1 (e.g., Neem oil spray 5ml/L)",
    "Specific cultural practice 2 (e.g., Prune and burn infected foliage)",
    "Bio-fungicide or companion measure (e.g., Trichoderma viride application)"
  ],
  "organic_protocol_gu": [
    "જૈવિક ઉપાય 1 (દા.ત. લીંબોળીનું તેલ 5 મિ.લી./લિટર સ્પ્રે)",
    "ખેતી પદ્ધતિ 2 (દા.ત. રોગિષ્ટ પાંદડાં તોડીને બાળી નાખવા)",
    "જૈવિક ફૂગનાશક 3 (દા.ત. ટ્રાઇકોડર્મા વિરીડીનો ઉપયોગ)"
  ],
  "industrial_protocol": [
    "Chemical treatment 1 with exact dosage (e.g., Mancozeb 75% WP @ 2g/L water)",
    "Spray interval or follow-up recommendation (e.g., Repeat spray after 10-12 days if needed)",
    "Safety or mixing precaution (e.g., Avoid spraying during peak sunshine)"
  ],
  "industrial_protocol_gu": [
    "રાસાયણિક દવા 1 ચોક્કસ માપ સાથે (દા.ત. મેન્કોઝેબ 75% WP @ 2 ગ્રામ/લિટર)",
    "બીજો સ્પ્રે અથવા સાવચેતી (દા.ત. 10-12 દિવસ પછી જરૂર જણાય તો ફરી છંટકાવ)"
  ]
}}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": b64_image
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "topK": 32,
            "topP": 0.9,
            "maxOutputTokens": 1024,
            "responseMimeType": "application/json"
        }
    }

    headers = {"Content-Type": "application/json"}

    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts and "text" in parts[0]:
                        raw_text = parts[0]["text"].strip()
                        # Clean code blocks if present
                        if raw_text.startswith("```json"):
                            raw_text = raw_text[7:]
                        if raw_text.startswith("```"):
                            raw_text = raw_text[3:]
                        if raw_text.endswith("```"):
                            raw_text = raw_text[:-3]
                        raw_text = raw_text.strip()
                        result = json.loads(raw_text)
                        logger.info(f"[Gemini Vision] Successfully analyzed image with {model}")
                        return result
            else:
                logger.warning(f"[Gemini Vision] Model {model} returned status {resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            logger.warning(f"[Gemini Vision] Error calling {model}: {e}")
            continue

    return None
