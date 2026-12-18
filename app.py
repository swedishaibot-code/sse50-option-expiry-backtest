import streamlit as st
from data_loader import fetch_active_50etf_options, load_historical_parquet

st.set_page_config(page_title="上证50ETF期权末日轮回测", layout="wide")
st.title("📈 上证50ETF期权末日轮回测系统 (MVP)")

with st.sidebar:
    st.header("回测参数设置")
    data_mode = st.radio(
        "数据源模式",
        ["AkShare 实时/当日演示", "本地历史 Parquet (2015–2026)"],
    )
    entry_time = st.selectbox(
        "介入时间节点",
        ["09:30", "10:00", "10:30", "11:30", "13:30", "14:30"],
    )
    direction = st.radio(
        "交易方向",
        ["SELL (卖方 - 0元/张)", "BUY (买方 - 2元/张)"],
    )
    opt_type = st.radio("期权类型", ["CALL (认购)", "PUT (认沽)"])
    otm_level = st.slider("虚值档位 (0=平值, 1=虚1档)", 0, 5, 1)
    min_vol = st.number_input("最小成交量过滤（张）", min_value=0, value=5)
    slippage = st.number_input("滑点（跳数，1跳=0.0001元）", min_value=0, value=1)

if data_mode == "AkShare 实时/当日演示":
    st.info(
        "💡 当前使用 AkShare 免费接口：受数据源限制仅能获取当日分钟行情，用于演示选合约逻辑与看板交互。"
    )
    if st.button("拉取当前活跃 50ETF 期权合约"):
        with st.spinner("正在从 AkShare 获取合约列表..."):
            df_codes = fetch_active_50etf_options()
            if df_codes.empty:
                st.warning(
                    "未获取到合约数据：Streamlit Cloud 位于海外节点，新浪/东财接口可能存在访问限制或当前为非交易时段。"
                    "建议本地运行测试或切换至「本地历史 Parquet」模式。"
                )
            else:
                st.success(f"成功获取 {len(df_codes)} 个活跃期权合约")
                st.dataframe(df_codes.head(20), use_container_width=True)
else:
    hist_df = load_historical_parquet()
    if hist_df.empty:
        st.warning(
            "尚未检测到本地历史 Parquet 数据文件，请将按年切分的 `50etf_opt_YYYY.parquet` 放入 `./data_parquet` 目录。"
        )
    else:
        st.success(f"已加载历史数据，共 {len(hist_df):,} 行记录")