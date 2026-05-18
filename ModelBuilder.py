import nse_data_fetcher as nse
import numpy as np
import pandas as pd
import time
import pytz
from Sendnotification import send_telegram_notification
from datetime import datetime, date, timedelta
from intraday_prediction_model import IntradayPredictionModel


def volumebreakout(data):
    #data=nse.fetch_data(ticker_symbol+".NS","60m","30d")
    data['DateStr'] = data.index.astype(str)
    yesterday = date.today() - timedelta(days=1)
    yesterday_str = yesterday.strftime("%Y-%m-%d")
    result = data[data.iloc[:, 9].str.contains(yesterday_str, na=False)]
    prevdayClosePrice = result['Close'].iloc[0]
    prev1volume =data['Volume'].iloc[1]
    prev2volume = data['Volume'].iloc[2]
    prev1mClose= data['Close'].iloc[1]
    prev1mOpen = data['Open'].iloc[1]
    changefromyesterday = ((prev1mClose - prevdayClosePrice)/prevdayClosePrice)*100
    volumetransaction1= prev1volume*prev1mClose
    if prev2volume==0: 
        prev2volume=1
    changeinvolume = (prev2volume-prev1volume)/prev2volume
    percentChange = ((prev1mClose-prev1mOpen)/prev1mOpen)*100
    mavariation = ((data['SMA_9'].iloc[0]- data['SMA_26'].iloc[0])/data['SMA_26'].iloc[0])*100
    mavariationwithcopen = ((data['Open'].iloc[0]-data['SMA_9'].iloc[0])/data['SMA_9'].iloc[0])*100
    if percentChange>2 and (volumetransaction1 > 100000000 or changeinvolume>0.8) and mavariation>0.5 and mavariationwithcopen>0.1 and changefromyesterday>2.5:
        return 'Bullish with Volume Breakout'
    if percentChange<-2 and (volumetransaction1 > 100000000 or changeinvolume>0.8) and mavariation<-0.5 and mavariationwithcopen<-0.1 and changefromyesterday<-2.5:
        return 'Bearish with Volume Breakout'
    else:
        return 'No Breakout'
ist_timezone = pytz.timezone('Asia/Kolkata')
allstocks = pd.read_csv('AllOptionsStocks.csv')




for i in range(1):
    higher_timeframe = '30m'
    lower_timeframe = '5m'
    time_period = '30d'
    datafornotification = ""
    datafornotification = pd.DataFrame(columns=['Stock Symbol','Analysis'])
    for index, row in allstocks.iterrows():
        symbol = row['Symbol']
        try:
            #data=nse.fetch_data(symbol+".NS","60m","30d")
            #analysisresult = volumebreakout(data)
            higher_df = nse.fetch_data(symbol+".NS", higher_timeframe, time_period)
            higher_df = higher_df.sort_index(ascending=True)
            lower_df = nse.fetch_data(symbol+".NS", lower_timeframe, time_period)
            lower_df = lower_df.sort_index(ascending=True)
            model = IntradayPredictionModel(higher_timeframe, lower_timeframe)
            prediction = model.predict(higher_df, lower_df)
        except:
            print ('Error while fetching data for '+ symbol)
            continue
        if prediction['final_decision'] == 'No Trade':
            continue
        #print(prediction)
        datafornotification.loc[len(datafornotification)] = [symbol,prediction['final_decision']]
        #print(symbol, prediction['final_decision'])
    markdown_msg = datafornotification.to_markdown(index=False)
    formatted_payload = f"```\n{markdown_msg}\n```"
    current_time_ist = datetime.now(ist_timezone)
    #print(formatted_payload)    
    send_telegram_notification("Analysis report at Time:"+ current_time_ist.strftime("%H:%M:%S") +"\n"+formatted_payload)