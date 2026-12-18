import akshare as ak
import pandas as pd
from pathlib import Path


def fetch_active_50etf_options() -> pd.DataFrame:
    """获取当前挂牌的上证50ETF期权合约列表（带异常处理与多源兜底）"""
    all_codes = []

    # 方案1：新浪接口
    try:
        months_df = ak.option_sse_list_sina(symbol="50ETF", exchange="null")
        for m in months_df[:2]:
            for opt_type in ["看涨期权", "看跌期权"]:
                try:
                    df = ak.option_sse_codes_sina(
                        symbol=opt_type, trade_date=m, underlying="510050"
                    )
                    if df is not None and not df.empty:
                        all_codes.extend(df.iloc[:, 0].astype(str).tolist())
                except Exception:
                    continue
        if all_codes:
            return pd.DataFrame({"contract_code": list(dict.fromkeys(all_codes))})
    except Exception:
        pass

    # 方案2：东方财富实时期权行情接口兜底（对海外 IP 兼容性通常更好）
    try:
        em_df = ak.option_current_em()
        if em_df is not None and not em_df.empty:
            mask = em_df.apply(
                lambda col: col.astype(str).str.contains("50ETF", na=False)
            ).any(axis=1)
            filtered = em_df[mask].copy()
            if not filtered.empty:
                return filtered
    except Exception:
        pass

    return pd.DataFrame()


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