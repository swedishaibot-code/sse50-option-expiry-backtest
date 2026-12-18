import akshare as ak
import pandas as pd
from pathlib import Path

def fetch_active_50etf_options() -> pd.DataFrame:
    """获取当前挂牌的上证50ETF期权合约列表（新浪/上交所源）"""
    months_df = ak.option_sse_list_sina(symbol="50ETF", exchange="null")
    all_codes = []
    for m in months_df[:2]:
        call_df = ak.option_sse_codes_sina(symbol="看涨期权", trade_date=m, underlying="510050")
        put_df = ak.option_sse_codes_sina(symbol="看跌期权", trade_date=m, underlying="510050")
        for _, row in pd.concat([call_df, put_df]).iterrows():
            all_codes.append(row.iloc[0])
    return pd.DataFrame({"contract_code": all_codes})

def fetch_intraday_minute_akshare(contract_code: str) -> pd.DataFrame:
    """
    获取单个期权合约当天的分钟数据（AkShare限制：仅支持当日）
    用于MVP演示和日常收盘后归档积累数据
    """
    try:
        df = ak.option_sse_minute_sina(symbol=contract_code)
        df["contract_code"] = contract_code
        return df
    except Exception:
        return pd.DataFrame()

def load_historical_parquet(data_dir: str = "./data_parquet", years: list = None) -> pd.DataFrame:
    """预留接口：后续拿到 2015-2026 历史数据包后按年切分放入 ./data_parquet"""
    path = Path(data_dir)
    files = sorted(path.glob("50etf_opt_*.parquet"))
    if years:
        files = [f for f in files if any(str(y) in f.name for y in years)]
    if not files:
        return pd.DataFrame()
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
