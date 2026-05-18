import nse_data_fetcher as nse
import numpy as np
import pandas as pd
from datetime import datetime , timedelta, date

ticker_symbol='RELIANCE'
data=nse.fetch_data(ticker_symbol+".NS","15m","30d")
prev1volume = data['Volume'].iloc[0]
prev1mClose = data['Close'].iloc[1]
prev1mOpen = data['Open'].iloc[0]
data['DateStr'] = data.index.astype(str)
yesterday = date.today() - timedelta(days=1)
yesterday_str = yesterday.strftime("%Y-%m-%d")
result = data[data.iloc[:, 9].str.contains(yesterday_str, na=False)]
prevdayClosePrice = result['Close'].iloc[0]
print(data)
print(prevdayClosePrice)