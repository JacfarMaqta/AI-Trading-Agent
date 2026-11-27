import time
from mt5_connector import connect_mt5, get_market_data, execute_trade
from agent_brain import analyze_market

SYMBOL = "XAUUSD.ecn"
CHECK_INTERVAL_SEC = 60  # Beddel 900 haddii aad rabto 15 daqiiqo

if __name__ == "__main__":
    if connect_mt5():
        print(f"AI Trading Agent wuxuu bilaabay la socodka {SYMBOL} (interval: {CHECK_INTERVAL_SEC}s)...")
        while True:
            try:
                data = get_market_data(SYMBOL)
                decision = analyze_market(data, SYMBOL)
                print(f"Go'aanka AI-ga: {decision}")
                
                if decision["action"] in ["BUY", "SELL"]:
                    res = execute_trade(SYMBOL, decision["action"], decision["sl_points"], decision["tp_points"])
                    print("Natiijada Dalabka:", res)
                else:
                    print(f"Fursad BUY/SELL ma jirto ({decision['action']}). Waxaan sugayaa {CHECK_INTERVAL_SEC} ilbiriqsi...")
                
                time.sleep(CHECK_INTERVAL_SEC)
            except KeyboardInterrupt:
                print("\nAI Trading Agent waa la joojiyay.")
                break
            except Exception as e:
                print("Cilad ayaa dhacday:", e)
                time.sleep(30)
