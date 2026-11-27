import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_market(market_data_str, symbol="XAUUSD"):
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
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )
    
    clean_json = response.text.replace('`json', '').replace('`', '').strip()
    return json.loads(clean_json)
