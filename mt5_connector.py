import MetaTrader5 as mt5
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

def connect_mt5():
    if not mt5.initialize():
        print("MT5 initialize failed:", mt5.last_error())
        return False
    
    login = int(os.getenv("MT5_LOGIN"))
    password = os.getenv("MT5_PASSWORD")
    server = os.getenv("MT5_SERVER")
    
    if not mt5.login(login, password=password, server=server):
        print("MT5 login failed:", mt5.last_error())
        return False
    print("Si guul leh ayaa loogu xirmay MT5!")
    return True

def get_market_data(symbol="XAUUSD.ecn", timeframe=mt5.TIMEFRAME_M15, bars=100):
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df[['time', 'open', 'high', 'low', 'close', 'tick_volume']].tail(30).to_string()

def execute_trade(symbol, action, sl_points, tp_points):
    account_info = mt5.account_info()
    balance = account_info.balance
    risk_amount = balance * 0.01  # 1% Risk Management
    
    tick_value = mt5.symbol_info(symbol).trade_tick_value
    lot_size = round(risk_amount / (sl_points * tick_value), 2)
    lot_size = max(lot_size, 0.01)

    price = mt5.symbol_info_tick(symbol).ask if action == "BUY" else mt5.symbol_info_tick(symbol).bid
    point = mt5.symbol_info(symbol).point
    
    order_type = mt5.ORDER_TYPE_BUY if action == "BUY" else mt5.ORDER_TYPE_SELL
    sl = price - (sl_points * point) if action == "BUY" else price + (sl_points * point)
    tp = price + (tp_points * point) if action == "BUY" else price - (tp_points * point)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot_size,
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 202601,
        "comment": "AI_Agent_SMC",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    
    result = mt5.order_send(request)
    return result
