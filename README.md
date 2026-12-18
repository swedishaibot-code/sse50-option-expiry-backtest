# 上证50ETF期权末日轮回测系统 (MVP)

## 目录结构
- `data_loader.py`：数据层（支持 AkShare 实时/当日抓取 & 本地按年切分 Parquet 切换）
- `engine.py`：回测核心引擎（买方 2 元/张、卖方 0 元/张费率、滑点、流动性过滤、持有到期结算）
- `app.py`：Streamlit 交互看板
- `data_parquet/`：后续存放 `50etf_opt_YYYY.parquet` 历史数据的目录

## 本地运行
```bash
pip install -r requirements.txt
streamlit run app.py
```
