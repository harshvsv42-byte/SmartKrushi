"""
==============================================================================
SMARTKRUSHI - Agmarknet Live Price Fetcher
==============================================================================
Fetches REAL live mandi prices from India's official open data portal:
  data.gov.in  (Ministry of Agriculture - AGMARKNET data)

HOW IT WORKS:
  1. First tries data.gov.in API with your free API key (DATA_GOV_API_KEY in .env)
  2. If API key is missing or API is down → falls back to curated benchmark data
  3. Results are cached for 6 hours in memory (so server stays fast)

HOW TO GET YOUR FREE API KEY:
  1. Go to: https://data.gov.in
  2. Click "Register" → create free account
  3. After login → go to your profile → copy "API Key"
  4. Add to backend/.env:  DATA_GOV_API_KEY=your_key_here
  5. Restart backend server → live prices start working!

DATA SOURCE:
  Resource ID: 9ef84268-d588-465a-a308-a864a43d0070
  (Current Daily Price of Various Commodities from Various Markets)
  Updated daily by Ministry of Agriculture & Farmers Welfare
==============================================================================
"""

import os
import datetime
import logging
import requests
from pathlib import Path

# Ensure .env is loaded even if this module is imported before Django fully starts
_env_path = Path(__file__).resolve().parent.parent / '.env'
if _env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path, override=False)  # override=False: don't overwrite already-set env vars
    except ImportError:
        pass

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# In-memory cache  {cache_key: (data, fetched_at_datetime)}
# ---------------------------------------------------------------------------
_PRICE_CACHE: dict = {}
CACHE_HOURS = 6  # refresh every 6 hours

# ---------------------------------------------------------------------------
# data.gov.in API config
# ---------------------------------------------------------------------------
DATA_GOV_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
DATA_GOV_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"

# Commodities we care about (map display-name → API commodity name)
COMMODITY_MAP = {
    # Spices
    "Cumin":        ["Jeera", "Cumin"],
    "Fennel":       ["Fennel", "Saunf", "Variyali"],
    "Coriander":    ["Coriander(Leaves)", "Corriander seed", "Coriander", "Dhaniya"],
    "Turmeric":     ["Turmeric", "Haldi"],
    "Isabgol":      ["Isabgol", "Psyllium"],
    # Cash Crops
    "Cotton":       ["Cotton", "Cotton(Lint)"],
    "Sugarcane":    ["Sugarcane", "Gur(Jaggery)", "Jaggery"],
    # Oilseeds
    "Groundnut":    ["Groundnut", "Groundnut Pod (Raw)", "Peanut"],
    "Sesame":       ["Seasum(Sesame)", "Til", "Sesamum"],
    "Mustard":      ["Mustard", "Mustard (Sarson)"],
    "Castor":       ["Castor Seed"],
    "Soybean":      ["Soyabean", "Soybean"],
    # Grains & Pulses
    "Wheat":        ["Wheat"],
    "Gram":         ["Bengal Gram(Gram)(Whole)", "Gram", "Kabuli Gram"],
    "Pigeon Pea":   ["Arhar (Tur/Red Gram)(Whole)", "Tur", "Pigeon Pea"],
    "Green Gram":   ["Green Gram (Moong)(Whole)", "Moong"],
    "Black Gram":   ["Black Gram (Urd Beans)(Whole)", "Urad"],
    "Bajra":        ["Bajra(Pearl Millet/Cumbu)"],
    "Jowar":        ["Jowar(Sorghum)"],
    "Maize":        ["Maize"],
    "Paddy":        ["Paddy(Dhan)(Common)", "Paddy(Dew)", "Rice"],
    # Vegetables
    "Onion":        ["Onion"],
    "Potato":       ["Potato"],
    "Garlic":       ["Garlic"],
    "Tomato":       ["Tomato"],
    "Brinjal":      ["Brinjal", "Eggplant"],
    "Cabbage":      ["Cabbage"],
    "Cauliflower":  ["Cauliflower"],
    "Bhindi":       ["Bhindi(Ladies Finger)", "Okra", "Lady Finger"],
    "Green Chilli": ["Green Chilli", "Chilli Red", "Dry Chillies"],
    "Cluster Beans":["Cluster Beans", "Guar"],
    "Bottle Gourd": ["Bottle Gourd", "Lauki"],
    "Ginger":       ["Ginger(Green)", "Ginger(Dry)", "Ginger"],
    "Carrot":       ["Carrot"],
    "Cucumber":     ["Cucumbar(Kheera)", "Cucumber"],
    "Bitter Gourd": ["Bitter Gourd", "Karela"],
    "Pumpkin":      ["Pumpkin"],
    "Capsicum":     ["Capsicum", "Shimla Mirch"],
    "Radish":       ["Raddish", "Radish"],
    "Peas":         ["Peas Wet", "Green Peas", "Peas(Dry)"],
    "Spinach":      ["Spinach", "Palak"],
    # Fruits
    "Mango":        ["Mango", "Mango (Raw-Ripe)"],
    "Banana":       ["Banana", "Banana - Green"],
    "Pomegranate":  ["Pomegranate", "Anar"],
    "Papaya":       ["Papaya"],
    "Sapota":       ["Sapota", "Chikoos(Sapota)", "Chikoo"],
    "Guava":        ["Guava"],
    "Watermelon":   ["Water Melon", "Watermelon"],
    "Lemon":        ["Lemon", "Lime"],
    "Apple":        ["Apple"],
    "Grapes":       ["Grapes"],
    "Orange":       ["Orange"],
    "Sweet Lime":   ["Mousambi(Sweet Lime)", "Sweet Lime"],
    "Pineapple":    ["Pine Apple", "Pineapple"],
}

# Gujarat mandis as named in AGMARKNET
GUJARAT_MARKETS = [
    "Gondal", "Rajkot", "Unjha", "Amreli", "Mahuva",
    "Junagadh", "Himmatnagar", "Deesa", "Surat", "Dahod",
    "Patan", "Morbi", "Jamnagar", "Anand",
]

# Gujarati name map for display
MARKET_GU_NAMES = {
    "Gondal":       "ગોંડલ માર્કેટ યાર્ડ",
    "Rajkot":       "રાજકોટ બેડી માર્કેટ યાર્ડ",
    "Unjha":        "ઊંઝા માર્કેટ યાર્ડ (મસાલા બજાર)",
    "Amreli":       "અમરેલી માર્કેટ યાર્ડ",
    "Mahuva":       "મહુવા માર્કેટ યાર્ડ (ડુંગળી બજાર)",
    "Junagadh":     "જૂનાગઢ માર્કેટ યાર્ડ",
    "Himmatnagar":  "હિંમતનગર માર્કેટ યાર્ડ",
    "Deesa":        "ડીસા માર્કેટ યાર્ડ (બટાટા બજાર)",
    "Surat":        "સુરત માર્કેટ યાર્ડ",
    "Dahod":        "દાહોદ માર્કેટ યાર્ડ",
    "Patan":        "પાટણ માર્કેટ યાર્ડ",
    "Morbi":        "મોરબી માર્કેટ યાર્ડ",
    "Jamnagar":     "જામનગર હાપા માર્કેટ યાર્ડ",
    "Anand":        "આણંદ માર્કેટ યાર્ડ",
}

COMMODITY_GU = {
    "Cumin":        "જીરું (Cumin)",
    "Fennel":       "વરિયાળી",
    "Coriander":    "ધાણા / ધાણી",
    "Turmeric":     "હળદર",
    "Isabgol":      "ઈસબગુલ",
    "Cotton":       "કપાસ (શંકર-6)",
    "Sugarcane":    "શેરડી / ગોળ",
    "Groundnut":    "મગફળી (GG-20)",
    "Sesame":       "તલ (સફેદ)",
    "Mustard":      "રાયડો / સરસવ",
    "Castor":       "એરંડા",
    "Soybean":      "સોયાબીન",
    "Wheat":        "ઘઉં (લોકવાન)",
    "Gram":         "ચણા (કાબૂલી / દેશી)",
    "Pigeon Pea":   "તુવેર",
    "Green Gram":   "મગ",
    "Black Gram":   "અડદ",
    "Bajra":        "બાજરી",
    "Jowar":        "જુવાર",
    "Maize":        "મકાઈ",
    "Paddy":        "ડાંગર",
    "Onion":        "ડુંગળી",
    "Potato":       "બટાટા",
    "Garlic":       "લસણ",
    "Tomato":       "ટામેટા",
    "Brinjal":      "રીંગણ",
    "Cabbage":      "કોબીજ",
    "Cauliflower":  "ફ્લાવર (ફૂલકોબી)",
    "Bhindi":       "ભીંડા",
    "Green Chilli": "લીલા મરચા",
    "Cluster Beans":"ગવારફળી",
    "Bottle Gourd": "દૂધી",
    "Ginger":       "આદુ",
    "Carrot":       "ગાજર",
    "Cucumber":     "કાકડી",
    "Bitter Gourd": "કારેલા",
    "Pumpkin":      "કોળું",
    "Capsicum":     "શિમલા મરચા",
    "Radish":       "મૂળા",
    "Peas":         "વટાણા",
    "Spinach":      "પાલક",
    "Mango":        "કેરી (કેસર / હાફૂસ)",
    "Banana":       "કેળા (G-9)",
    "Pomegranate":  "દાડમ (ભગવા)",
    "Papaya":       "પપૈયા",
    "Sapota":       "ચીકુ (કાલીપત્તી)",
    "Guava":        "જામફળ",
    "Watermelon":   "તરબૂચ",
    "Lemon":        "લીંબુ (કાગદી)",
    "Apple":        "સફરજન",
    "Grapes":       "દ્રાક્ષ",
    "Orange":       "સંતરા",
    "Sweet Lime":   "મોસંબી",
    "Pineapple":    "અનાનસ",
}

COMMODITY_CATEGORY = {
    "Cumin":        "spices",
    "Fennel":       "spices",
    "Coriander":    "spices",
    "Turmeric":     "spices",
    "Isabgol":      "spices",
    "Cotton":       "cash_crop",
    "Sugarcane":    "cash_crop",
    "Groundnut":    "oilseeds",
    "Sesame":       "oilseeds",
    "Mustard":      "oilseeds",
    "Castor":       "oilseeds",
    "Soybean":      "oilseeds",
    "Wheat":        "grains",
    "Gram":         "grains",
    "Pigeon Pea":   "grains",
    "Green Gram":   "grains",
    "Black Gram":   "grains",
    "Bajra":        "grains",
    "Jowar":        "grains",
    "Maize":        "grains",
    "Paddy":        "grains",
    "Onion":        "vegetables",
    "Potato":       "vegetables",
    "Garlic":       "vegetables",
    "Tomato":       "vegetables",
    "Brinjal":      "vegetables",
    "Cabbage":      "vegetables",
    "Cauliflower":  "vegetables",
    "Bhindi":       "vegetables",
    "Green Chilli": "vegetables",
    "Cluster Beans":"vegetables",
    "Bottle Gourd": "vegetables",
    "Ginger":       "vegetables",
    "Carrot":       "vegetables",
    "Cucumber":     "vegetables",
    "Bitter Gourd": "vegetables",
    "Pumpkin":      "vegetables",
    "Capsicum":     "vegetables",
    "Radish":       "vegetables",
    "Peas":         "vegetables",
    "Spinach":      "vegetables",
    "Mango":        "fruits",
    "Banana":       "fruits",
    "Pomegranate":  "fruits",
    "Papaya":       "fruits",
    "Sapota":       "fruits",
    "Guava":        "fruits",
    "Watermelon":   "fruits",
    "Lemon":        "fruits",
    "Apple":        "fruits",
    "Grapes":       "fruits",
    "Orange":       "fruits",
    "Sweet Lime":   "fruits",
    "Pineapple":    "fruits",
}

CATEGORY_GU = {
    "spices":     "મસાલા પાક",
    "cash_crop":  "રોકડિયા પાક",
    "oilseeds":   "તેલીબિયાં",
    "grains":     "અનાજ & કઠોળ",
    "vegetables": "શાકભાજી",
    "fruits":     "ફળો",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_cache_valid(key: str) -> bool:
    if key not in _PRICE_CACHE:
        return False
    _, fetched_at = _PRICE_CACHE[key]
    age = datetime.datetime.now() - fetched_at
    return age.total_seconds() < CACHE_HOURS * 3600


def _get_api_key() -> str:
    return os.environ.get("DATA_GOV_API_KEY", "").strip()


def _commodity_display_name(api_commodity: str) -> str:
    """Find our canonical display name for an API commodity string."""
    api_lower = api_commodity.lower()
    for display, variants in COMMODITY_MAP.items():
        for v in variants:
            if v.lower() in api_lower or api_lower in v.lower():
                return display
    return api_commodity  # fallback: use raw name


def _fetch_from_data_gov(state: str = "Gujarat", limit: int = 500) -> list:
    """
    Call data.gov.in API and return raw records for Gujarat.
    Returns [] on any error.
    """
    api_key = _get_api_key()
    if not api_key:
        logger.info("[Agmarknet] No DATA_GOV_API_KEY set — using fallback data.")
        return []

    params = {
        "api-key": api_key,
        "format": "json",
        "limit": limit,
        "filters[State.Name]": state,
    }

    try:
        # data.gov.in silently stalls requests that carry the default
        # python-requests User-Agent, so send an explicit one.
        headers = {"User-Agent": "SmartKrushi/1.0", "Accept": "application/json"}
        resp = requests.get(DATA_GOV_API_URL, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        records = data.get("records", [])
        logger.info(f"[Agmarknet] Fetched {len(records)} records from data.gov.in")
        return records
    except requests.exceptions.RequestException as e:
        logger.warning(f"[Agmarknet] API call failed: {e} — using fallback data.")
        return []
    except Exception as e:
        logger.error(f"[Agmarknet] Unexpected error: {e}")
        return []


def _normalize_record(raw: dict, idx: int) -> dict | None:
    """
    Convert a raw data.gov.in record into our internal format.
    Returns None if record is not useful.
    """
    try:
        commodity_raw = raw.get("Commodity", raw.get("commodity", ""))
        market = raw.get("Market", raw.get("market", ""))
        district = raw.get("District.Name", raw.get("district", ""))
        min_p = float(raw.get("Min Price", raw.get("min_price", 0)) or 0)
        max_p = float(raw.get("Max Price", raw.get("max_price", 0)) or 0)
        modal_p = float(raw.get("Modal Price", raw.get("modal_price", 0)) or 0)
        arrival_date = raw.get("Arrival Date", raw.get("arrival_date", ""))

        if modal_p <= 0 or not commodity_raw:
            return None

        display_name = _commodity_display_name(commodity_raw)
        category = COMMODITY_CATEGORY.get(display_name, "grains")

        # Prices from API are per quintal (100 kg). Convert to per 20 kg (1 man).
        price_20kg_min = round(min_p / 5)
        price_20kg_max = round(max_p / 5)
        price_20kg_modal = round(modal_p / 5)

        return {
            "id": idx,
            "crop_name": f"{display_name} ({COMMODITY_GU.get(display_name, '')})",
            "crop_name_gu": COMMODITY_GU.get(display_name, display_name),
            "crop_name_hi": commodity_raw,
            "category": category,
            "category_gu": CATEGORY_GU.get(category, ""),
            "variety": commodity_raw,
            "mandi": f"APMC {market}",
            "mandi_gu": MARKET_GU_NAMES.get(market, f"{market} માર્કેટ"),
            "district": district,
            "state": "Gujarat",
            "price_20kg_min": price_20kg_min,
            "price_20kg_max": price_20kg_max,
            "price_20kg_modal": price_20kg_modal,
            "min_price": int(min_p),
            "max_price": int(max_p),
            "modal_price": int(modal_p),
            "unit": "Quintal",
            "unit_gu": "20 કિલો (મણ)",
            "arrival_qty": "APMC Live",
            "trend": "stable",
            "change_pct": 0.0,
            "change_text": "Live APMC",
            "date": arrival_date or datetime.date.today().isoformat(),
            "is_live": True,
        }
    except Exception as e:
        logger.debug(f"[Agmarknet] Could not normalize record: {e}")
        return None


def fetch_gujarat_prices() -> tuple[list, bool]:
    """
    Main entry point.  Returns (prices_list, is_live).
    is_live=True  → data came from data.gov.in API
    is_live=False → data came from curated fallback
    """
    cache_key = "gujarat_prices"

    # Return cached if still valid
    if _is_cache_valid(cache_key):
        data, _ = _PRICE_CACHE[cache_key]
        logger.info("[Agmarknet] Returning cached prices.")
        return data, bool(data and data[0].get("is_live"))

    # Try live API and merge with curated benchmark items so all 44+ crops/fruits/vegetables stay available
    from dashboard.market_views import get_base_prices
    benchmark = get_base_prices()

    raw_records = _fetch_from_data_gov()
    if raw_records:
        live_prices = []
        seen_keys = set()
        for idx, rec in enumerate(raw_records, start=1):
            normalized = _normalize_record(rec, idx)
            if normalized:
                live_prices.append(normalized)
                seen_keys.add((normalized["crop_name"].split("(")[0].strip().lower(), normalized["mandi"].lower()))

        if live_prices:
            merged = list(live_prices)
            next_id = len(merged) + 1
            for item in benchmark:
                key = (item["crop_name"].split("(")[0].strip().lower(), item["mandi"].lower())
                if key not in seen_keys:
                    item_copy = dict(item)
                    item_copy["id"] = next_id
                    merged.append(item_copy)
                    next_id += 1

            _PRICE_CACHE[cache_key] = (merged, datetime.datetime.now())
            logger.info(f"[Agmarknet] Cached {len(live_prices)} live + {len(merged) - len(live_prices)} benchmark prices.")
            return merged, True

    # Fallback to curated data (always works, no internet needed)
    logger.info("[Agmarknet] Using curated benchmark data as fallback.")
    _PRICE_CACHE[cache_key] = (benchmark, datetime.datetime.now())
    return benchmark, False


def clear_cache():
    """Clear the price cache (useful for testing or manual refresh)."""
    global _PRICE_CACHE
    _PRICE_CACHE = {}
    logger.info("[Agmarknet] Price cache cleared.")
