import time
from mt5_connector import connect_mt5, get_market_data, execute_trade
from agent_brain import analyze_market

SYMBOL = "XAUUSD.ecn"

if __name__ == "__main__":
    if connect_mt5():
        print(f"AI Trading Agent wuxuu bilaabay la socodka {SYMBOL}...")
        while True:
            try:
                data = get_market_data(SYMBOL)
                decision = analyze_market(data, SYMBOL)
                print(f"Go'aanka AI-ga: {decision}")
                
                if decision["action"] in ["BUY", "SELL"]:
                    res = execute_trade(SYMBOL, decision["action"], decision["sl_points"], decision["tp_points"])
                    print("Natiijada Dalabka:", res)
                
                # Sug 15 daqiiqo (900 ilbiriqsi) ka hor shumaca xiga
                time.sleep(900)
            except Exception as e:
                print("Cilad ayaa dhacday:", e)
                time.sleep(60)
