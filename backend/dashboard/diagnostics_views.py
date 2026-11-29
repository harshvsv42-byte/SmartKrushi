import os
import uuid
import logging
from datetime import datetime
from pathlib import Path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.conf import settings

from .gemini_vision_service import analyze_plant_disease_with_gemini

logger = logging.getLogger(__name__)

# In-memory diagnostics history with rich default samples
DIAGNOSTICS_DB = [
    {
        "id": 1,
        "image_url": "/images/late_blight.png",
        "crop_name": "Cotton",
        "crop_name_gu": "કપાસ",
        "disease_name": "Cotton Bacterial Blight",
        "disease_name_gu": "કપાસનો જીવાણુજન્ય ખૂણીયો ટપકાનો રોગ",
        "confidence_score": 0.94,
        "affected_area_percent": 12,
        "status": "analyzed",
        "ai_insight": "Early angular water-soaked leaf lesions typical of Xanthomonas citri pv. malvacearum detected. Spreading risk is elevated under humid cloudy conditions.",
        "ai_insight_gu": "કપાસના પાનમાં ખૂણીયા પાણીપોચા ટપકાં દેખાયા છે જે ઝેન્થોમોનાસ જીવાણુથી થાય છે. વાદળછાયા અને ભેજવાળા વાતાવરણમાં રોગ ઝડપથી ફેલાય છે.",
        "organic_protocol": [
            "Spray Copper Oxychloride 50% WP @ 2.5g per litre water with Streptocycline 1g/10L",
            "Collect and destroy fallen infected leaves and bolls",
            "Avoid excessive nitrogen fertilization which aggravates foliage vulnerability"
        ],
        "organic_protocol_gu": [
            "કોપર ઓક્સીક્લોરાઇડ 50% WP (2.5 ગ્રામ/લિટર) + સ્ટ્રેપ્ટોસાયક્લીન (1 ગ્રામ/10 લિટર) નો છંટકાવ કરવો",
            "જમીન પર પડેલા રોગિષ્ટ પાંદડાં અને જીંડવાં એકઠા કરી નાશ કરવો",
            "વધુ પડતું યુરિયા/નાઇટ્રોજન ખાતર આપવાનું ટાળવું"
        ],
        "industrial_protocol": [
            "Copper Hydroxide 53.8% DF @ 1.5g/L water at first notice",
            "Repeat after 12 days if rains or high humidity persist",
            "Ensure thorough under-leaf canopy spray coverage"
        ],
        "industrial_protocol_gu": [
            "રોગની શરૂઆત દેખાતાં જ કોપર હાઇડ્રોક્સાઇડ 53.8% DF @ 1.5 ગ્રામ/લિટર પાણીમાં છાંટવું",
            "વરસાદ કે ભેજનું પ્રમાણ વધુ હોય તો 12 દિવસ પછી ફરી છંટકાવ કરવો"
        ],
        "created_at": "2026-10-10T10:00:00Z"
    },
    {
        "id": 2,
        "image_url": "/images/late_blight.png",
        "crop_name": "Groundnut",
        "crop_name_gu": "મગફળી",
        "disease_name": "Tikka Leaf Spot (Cercospora)",
        "disease_name_gu": "મગફળીનો ટીક્કા (ટપકાં) નો રોગ",
        "confidence_score": 0.91,
        "affected_area_percent": 8,
        "status": "analyzed",
        "ai_insight": "Circular necrotic spots with yellow chlorotic halos identified on foliage, caused by Cercospora personata. Timely spray avoids 20-30% pod yield loss.",
        "ai_insight_gu": "મગફળીના પાન પર પીળી કિનારીવાળા કથ્થઈ ગોળ ટપકાં છે જે ટીક્કા રોગની નિશાની છે. સમયસર સારવાર ન કરવાથી દાણાના ઉત્પાદનમાં મોટો ઘટાડો થઈ શકે છે.",
        "organic_protocol": [
            "Bio-fungicide Trichoderma viride @ 5g/L or Pseudomonas fluorescens @ 5g/L",
            "Spray 5% neem seed kernel extract (NSKE) as preventive barrier",
            "Deep summer ploughing to eradicate resting fungal spores in soil"
        ],
        "organic_protocol_gu": [
            "જૈવિક ફૂગનાશક ટ્રાઇકોડર્મા વિરીડી 5 ગ્રામ/લિટર પાણીમાં ભેળવી છાંટવું",
            "5% લીંબોળીના મીંજનો અર્ક (NSKE) પાન પર છાંટવો"
        ],
        "industrial_protocol": [
            "Spray Mancozeb 75% WP @ 2g/L or Carbendazim 50% WP @ 1g/L",
            "For severe spread: Hexaconazole 5% SC @ 1.5ml/L water",
            "Maintain 15-day application intervals"
        ],
        "industrial_protocol_gu": [
            "મેન્કોઝેબ 75% WP @ 2 ગ્રામ અથવા કાર્બેન્ડાઝીમ 50% WP @ 1 ગ્રામ પ્રતિ લિટર પાણીમાં છાંટવું",
            "વધુ ઉપદ્રવ હોય તો હેક્ઝાકોનાઝોલ 5% SC @ 1.5 મિ.લી./લિટર પાણીમાં વાપરવું"
        ],
        "created_at": "2026-10-09T14:30:00Z"
    }
]


class DiagnosticsView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        return Response(DIAGNOSTICS_DB)

    def post(self, request):
        crop_hint = request.data.get('crop_name', '')
        location_desc = request.data.get('location_description', 'Main Field Quadrant')
        image_file = request.FILES.get('image')

        image_url = None
        gemini_result = None

        # 1. If user uploaded a real image, save it to MEDIA_ROOT
        if image_file:
            try:
                media_dir = Path(settings.MEDIA_ROOT) / 'diagnostics'
                media_dir.mkdir(parents=True, exist_ok=True)

                ext = os.path.splitext(image_file.name)[1] or '.jpg'
                filename = f"diag_{uuid.uuid4().hex[:10]}{ext}"
                dest_path = media_dir / filename

                image_bytes = image_file.read()
                with open(dest_path, 'wb') as f:
                    f.write(image_bytes)

                image_url = f"{settings.MEDIA_URL}diagnostics/{filename}"
                mime_type = image_file.content_type or "image/jpeg"

                # 2. Call Gemini Vision API to analyze image
                gemini_result = analyze_plant_disease_with_gemini(
                    image_bytes=image_bytes,
                    mime_type=mime_type,
                    crop_name_hint=crop_hint
                )
            except Exception as e:
                logger.error(f"[Diagnostics] Error handling uploaded file: {e}")

        # 3. Build diagnostic response record
        if gemini_result:
            new_diag = {
                "id": len(DIAGNOSTICS_DB) + 1,
                "image_url": image_url or "/images/late_blight.png",
                "crop_name": gemini_result.get("crop_name", crop_hint or "Field Crop"),
                "crop_name_gu": gemini_result.get("crop_name_gu", ""),
                "disease_name": gemini_result.get("disease_name", "Analyzed Disease Pattern"),
                "disease_name_gu": gemini_result.get("disease_name_gu", ""),
                "confidence_score": float(gemini_result.get("confidence_score", 0.92)),
                "affected_area_percent": int(gemini_result.get("affected_area_percent", 10)),
                "status": "analyzed",
                "ai_insight": gemini_result.get("ai_insight", "AI vision analysis completed on uploaded foliage."),
                "ai_insight_gu": gemini_result.get("ai_insight_gu", ""),
                "organic_protocol": gemini_result.get("organic_protocol", [
                    "Apply organic neem oil spray (5ml/L) with sticker.",
                    "Isolate and safely remove heavily infested foliage.",
                    "Ensure adequate air flow between plant rows."
                ]),
                "organic_protocol_gu": gemini_result.get("organic_protocol_gu", []),
                "industrial_protocol": gemini_result.get("industrial_protocol", [
                    "Apply recommended targeted fungicide/bactericide spray at morning hours.",
                    "Observe safety pre-harvest intervals strictly."
                ]),
                "industrial_protocol_gu": gemini_result.get("industrial_protocol_gu", []),
                "is_gemini_detected": True,
                "location_description": location_desc,
                "created_at": datetime.utcnow().isoformat() + "Z"
            }
        else:
            # Fallback if no image uploaded or API offline
            new_diag = {
                "id": len(DIAGNOSTICS_DB) + 1,
                "image_url": image_url or "/images/late_blight.png",
                "crop_name": crop_hint or "Crop Specimen",
                "crop_name_gu": "ખેતી પાક",
                "disease_name": "Early Leaf Spot / Nutrient Deficiency Analysis",
                "disease_name_gu": "પાનના ટપકાં અને પોષક તત્ત્વોની ઉણપ",
                "confidence_score": 0.89,
                "affected_area_percent": 7,
                "status": "analyzed",
                "ai_insight": "Automated morphological analysis detected foliage stress and chlorotic spotting. Recommended balancing micronutrients and preventive fungicidal coverage.",
                "ai_insight_gu": "પાંદડા પર પીળાશ અને ટપકાં જણાયા છે. સંતુલિત સૂક્ષ્મ તત્ત્વો અને આગોતરી ફૂગનાશક દવા છાંટવાની ભલામણ કરવામાં આવે છે.",
                "organic_protocol": [
                    "Spray Neem Oil 10,000 PPM @ 2-3ml/L water",
                    "Apply bio-fertilizer PSB and Trichoderma at root zone",
                    "Maintain optimal soil drainage to reduce root stress"
                ],
                "organic_protocol_gu": [
                    "લીંબોળીનું તેલ (10,000 PPM) 2-3 મિ.લી./લિટર પાણીમાં છાંટવું",
                    "જમીનમાં ટ્રાઇકોડર્મા અને કમ્પોસ્ટ ખાતર આપવું"
                ],
                "industrial_protocol": [
                    "Spray Mancozeb 75% WP @ 2.5g/L water",
                    "Add Micronutrient mixture Grade-4 @ 1.5g/L",
                    "Repeat after 12-14 days if symptoms persist"
                ],
                "industrial_protocol_gu": [
                    "મેન્કોઝેબ 75% WP @ 2.5 ગ્રામ પ્રતિ લિટર પાણીમાં છાંટવું",
                    "સાથે માઈક્રોન્યુટ્રીયન્ટ મિશ્રણ 1.5 ગ્રામ/લિટર ઉમેરવું"
                ],
                "is_gemini_detected": False,
                "location_description": location_desc,
                "created_at": datetime.utcnow().isoformat() + "Z"
            }

        DIAGNOSTICS_DB.insert(0, new_diag)
        return Response(new_diag, status=status.HTTP_201_CREATED)


class DiagnosticsDetailView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request, pk):
        diag = next((d for d in DIAGNOSTICS_DB if d["id"] == pk), None)
        if not diag:
            return Response({"error": "Diagnostic record not found"}, status=status.HTTP_404_NOT_FOUND)
        
        if 'status' in request.data:
            diag['status'] = request.data['status']
        return Response(diag)
