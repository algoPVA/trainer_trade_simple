from utils.api_moex_loader import ApiMoexLoader
from datetime import date,timedelta

today = date.today()
start_date = str(today - timedelta(days=10))

tickers = ('SBER','GAZP','LKOH','ROSN','NVTK','TATN','YDEX','AFKS','GMKN','CHMF')
for t in tickers:
    loader = ApiMoexLoader(t)

    loader.save_df(start_date,timeframe=1,sformat='parquet')