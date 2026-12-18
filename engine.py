import pandas as pd
import numpy as np

def run_expiry_backtest(
    opt_df: pd.DataFrame,
    spot_price_at_entry: float,
    spot_price_at_expiry: float,
    entry_time: str = "09:30",      # 支持 "09:30", "11:30", "14:00" 等
    direction: str = "SELL",        # "BUY" (买方) 或 "SELL" (卖方)
    opt_type: str = "CALL",         # "CALL" 或 "PUT"
    otm_level: int = 1,             # 0=平值(ATM), 1=虚值1档, 2=虚值2档...
    contracts_per_trade: int = 1,   # 每次开仓张数
    buy_fee: float = 2.0,           # 买方手续费 2元/张
    sell_fee: float = 0.0,          # 卖方手续费 0元/张
    min_volume: int = 1,            # 流动性过滤：当根K线成交量 >= min_volume
    slippage_ticks: int = 1         # 滑点跳数（50ETF期权最小变动价位0.0001元）
) -> dict:
    """
    单期/多期末日轮回测核心函数
    opt_df 需包含字段: trade_date, time, contract_code, opt_type, strike, close, volume, multiplier
    """
    sub = opt_df[
        (opt_df["time"].astype(str).str.startswith(entry_time)) &
        (opt_df["opt_type"] == opt_type) &
        (opt_df["volume"] >= min_volume)
    ].copy()
    if sub.empty:
        return {"trades": pd.DataFrame(), "total_pnl": 0.0, "win_rate": 0.0}

    if opt_type == "CALL":
        candidates = sub[sub["strike"] >= spot_price_at_entry].sort_values("strike")
    else:
        candidates = sub[sub["strike"] <= spot_price_at_entry].sort_values("strike", ascending=False)

    if len(candidates) <= otm_level:
        return {"trades": pd.DataFrame(), "total_pnl": 0.0, "win_rate": 0.0}

    chosen = candidates.iloc[otm_level]
    multiplier = chosen.get("multiplier", 10000)  # 动态乘数，应对除权
    strike = chosen["strike"]
    entry_price = chosen["close"]

    tick_size = 0.0001
    if direction == "BUY":
        exec_price = entry_price + slippage_ticks * tick_size
        fee = buy_fee * contracts_per_trade
    else:
        exec_price = max(entry_price - slippage_ticks * tick_size, tick_size)
        fee = sell_fee * contracts_per_trade

    if opt_type == "CALL":
        intrinsic = max(spot_price_at_expiry - strike, 0.0)
    else:
        intrinsic = max(strike - spot_price_at_expiry, 0.0)

    if direction == "BUY":
        gross_pnl = (intrinsic - exec_price) * multiplier * contracts_per_trade
    else:
        gross_pnl = (exec_price - intrinsic) * multiplier * contracts_per_trade

    net_pnl = gross_pnl - fee

    trade_record = pd.DataFrame([{
        "contract_code": chosen["contract_code"],
        "entry_time": entry_time,
        "direction": direction,
        "strike": strike,
        "multiplier": multiplier,
        "entry_price": round(exec_price, 4),
        "expiry_intrinsic": round(intrinsic, 4),
        "fee": fee,
        "net_pnl": round(net_pnl, 2),
    }])

    return {
        "trades": trade_record,
        "total_pnl": round(net_pnl, 2),
        "win_rate": 100.0 if net_pnl > 0 else 0.0,
    }
