import os
import json
import re
import time
from datetime import datetime, timezone
from google import genai
from google.genai import errors
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-2.0-flash"]

def _extract_json(text: str) -> dict:
    cleaned = re.sub(r"`(?:json)?", "", text, flags=re.IGNORECASE).replace("`", "").strip()
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)
    data = json.loads(cleaned)

    action = str(data.get("action", "WAIT")).upper().strip()
    if action not in ("BUY", "SELL", "WAIT"):
        action = "WAIT"

    sl_points = int(data.get("sl_points", 0) or 0)
    tp_points = int(data.get("tp_points", 0) or 0)

    if action in ("BUY", "SELL"):
        if sl_points <= 0:
            sl_points = 300
        tp_points = sl_points * 3
    else:
        sl_points = 0
        tp_points = 0

    return {
        "action": action,
        "sl_points": sl_points,
        "tp_points": tp_points,
        "reason": str(data.get("reason", "")).strip()
    }

def analyze_market(market_data_str, symbol="XAUUSD.ecn"):
    now_utc = datetime.now(timezone.utc)
    utc_hour = now_utc.hour
    in_active_session = (7 <= utc_hour <= 20)
    session_label = f"{now_utc.strftime('%Y-%m-%d %H:%M')} UTC ({'ACTIVE_KILLZONE_LONDON_NY' if in_active_session else 'OFF_SESSION'})"

    prompt = f"""
    Waxaad tahay khabiir ku takhasusay Smart Money Concepts (SMC) iyo Order Flow ee suuqa {symbol}.
    Waqti xaadirka ah: {session_label}

    Xogta shumacyada suuqa:
    {market_data_str}

    Shuruudaha adag ee go'aan-qaadashada:
    1. Session Filter: Kaliya qaado fursad BUY ama SELL ah marka xogta/waqtigu ku jiro session firfircoon (London / New York, qiyaastii 07:00 - 20:00 UTC); haddii kale dooro "WAIT".
    2. Liquidity & MSS: Waa in la arko liquidity sweep (BSL ama SSL) oo ay xigto Market Structure Shift (MSS) cad.
    3. Failed FVG -> iFVG: Waa inuu jiro Fair Value Gap (FVG) hore oo fashilmay / la jabiyay oo isu beddelay Inversion Fair Value Gap (iFVG), iyadoo qiimuhu dib u tijaabinayo (re-test / displacement) iFVG-gaas.
    4. Risk-to-Reward: Haddii aad doorato "BUY" ama "SELL", tp_points waa inuu ahaadaa 3 jeer sl_points (1:3 R:R). Haddii shuruudaha 1-3 midkood maqan yahay, dooro "WAIT" oo sl_points=0, tp_points=0 ka dhig.

    Ku soo jawaab kaliya JSON qaabkan ah:
    {{"action": "BUY" ama "SELL" ama "WAIT", "sl_points": 300, "tp_points": 900, "reason": "Faahfaahin kooban oo MSS, iFVG, iyo session-ka ah"}}
    """

    for model_name in MODELS:
        for attempt in range(1, 4):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                return _extract_json(response.text)
            except errors.APIError as e:
                if e.code == 503 and attempt < 3:
                    wait_sec = attempt * 3
                    print(f"[{model_name}] 503 UNAVAILABLE, waxaan ku celinayaa {wait_sec}s ka dib (isku day {attempt}/3)...")
                    time.sleep(wait_sec)
                    continue
                if e.code in (404, 503):
                    print(f"[{model_name}] lama heli karo ({e.code}), waxaan u wareegayaa model-ka xiga...")
                    break
                raise
    raise RuntimeError("Dhammaan model-yada Gemini way ku fashilmeen culays ama helitaan la'aan.")
