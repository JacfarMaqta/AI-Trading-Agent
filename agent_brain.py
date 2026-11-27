import os
import json
import re
import time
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
    return json.loads(cleaned)

def analyze_market(market_data_str, symbol="XAUUSD.ecn"):
    prompt = f"""
    Waxaad tahay khabiir ku takhasusay Smart Money Concepts (SMC), Liquidity (BSL/SSL), Market Structure Shift (MSS), iyo Inversion Fair Value Gaps (iFVG).
    Falanqee xogtan suuqa ee {symbol}:
    {market_data_str}

    Go'aan ka gaar haddii ay jirto fursad BUY ah, SELL ah, ama WAIT (sugitaan).
    Shuruudaha:
    - Kaliya gal suuqa haddii uu jiro MSS iyo iFVG cad.
    - Risk-to-Reward waa inuu ahaadaa 1:3.

    Ku soo jawaab kaliya JSON qaabkan ah:
    {{"action": "BUY" ama "SELL" ama "WAIT", "sl_points": 300, "tp_points": 900, "reason": "Sababta kooban"}}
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
