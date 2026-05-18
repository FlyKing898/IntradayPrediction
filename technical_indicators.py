import pandas as pd
import numpy as np
import talib as ta

class TechnicalIndicators:
    """Calculate technical indicators for intraday trading"""
    
    @staticmethod
    def calculate_sma(df, period=20):
        """Calculate Simple Moving Average"""
        return df['Close'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(df, period=20):
        """Calculate Exponential Moving Average"""
        return df['Close'].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(df, period=14):
        """Calculate Relative Strength Index"""
        close_prices = df['Close'].iloc[:, 0] if isinstance(df['Close'], pd.DataFrame) else df['Close']
        return ta.RSI(close_prices, timeperiod=period)
    
    @staticmethod
    def calculate_atr(df, period=14):
        """Calculate Average True Range"""
        high = df['High'].iloc[:, 0] if isinstance(df['High'], pd.DataFrame) else df['High']
        low = df['Low'].iloc[:, 0] if isinstance(df['Low'], pd.DataFrame) else df['Low']
        close = df['Close'].iloc[:, 0] if isinstance(df['Close'], pd.DataFrame) else df['Close']
        return ta.ATR(high, low, close, timeperiod=period)
    
    @staticmethod
    def calculate_vwap(df):
        """Calculate Volume Weighted Average Price"""
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        volume = df['Volume'].iloc[:, 0] if isinstance(df['Volume'], pd.DataFrame) else df['Volume']
        vwap = (typical_price * volume).cumsum() / volume.cumsum()
        return vwap
    
    @staticmethod
    def calculate_adr(df, period=14):
        """Calculate Average Daily Range"""
        high = df['High'].iloc[:, 0] if isinstance(df['High'], pd.DataFrame) else df['High']
        low = df['Low'].iloc[:, 0] if isinstance(df['Low'], pd.DataFrame) else df['Low']
        daily_range = (high - low) / low * 100
        return daily_range.rolling(window=period).mean()
    
    @staticmethod
    def add_all_indicators(df):
        """Add all technical indicators to the DataFrame"""
        df = df.copy()
        
        # SMA indicators
        df['SMA_9'] = TechnicalIndicators.calculate_sma(df, 9)
        df['SMA_20'] = TechnicalIndicators.calculate_sma(df, 20)
        df['SMA_50'] = TechnicalIndicators.calculate_sma(df, 50)
        
        # EMA indicators
        df['EMA_9'] = TechnicalIndicators.calculate_ema(df, 9)
        df['EMA_20'] = TechnicalIndicators.calculate_ema(df, 20)
        
        # RSI
        df['RSI_14'] = TechnicalIndicators.calculate_rsi(df, 14)
        
        # ATR
        df['ATR_14'] = TechnicalIndicators.calculate_atr(df, 14)
        
        # VWAP
        df['VWAP'] = TechnicalIndicators.calculate_vwap(df)
        
        # ADR
        df['ADR_14'] = TechnicalIndicators.calculate_adr(df, 14)
        
        return df
    
    @staticmethod
    def get_indicator_sentiment(df, index):
        """Get overall sentiment from technical indicators"""
        if index < 50:  # Need enough data for indicators
            return None, {}
        
        current_close = df['Close'].iloc[index]
        
        signals = {}
        
        # SMA signals
        sma_9 = df['SMA_9'].iloc[index]
        sma_20 = df['SMA_20'].iloc[index]
        sma_50 = df['SMA_50'].iloc[index]
        
        if current_close > sma_9 > sma_20 > sma_50:
            signals['SMA'] = 'bullish'
        elif current_close < sma_9 < sma_20 < sma_50:
            signals['SMA'] = 'bearish'
        else:
            signals['SMA'] = 'neutral'
        
        # EMA signals
        ema_9 = df['EMA_9'].iloc[index]
        ema_20 = df['EMA_20'].iloc[index]
        
        if current_close > ema_9 > ema_20:
            signals['EMA'] = 'bullish'
        elif current_close < ema_9 < ema_20:
            signals['EMA'] = 'bearish'
        else:
            signals['EMA'] = 'neutral'
        
        # RSI signals
        rsi = df['RSI_14'].iloc[index]
        if rsi > 70:
            signals['RSI'] = 'bearish'  # Overbought
        elif rsi < 30:
            signals['RSI'] = 'bullish'  # Oversold
        else:
            signals['RSI'] = 'neutral'
        
        # VWAP signals
        vwap = df['VWAP'].iloc[index]
        if current_close > vwap:
            signals['VWAP'] = 'bullish'
        elif current_close < vwap:
            signals['VWAP'] = 'bearish'
        else:
            signals['VWAP'] = 'neutral'
        
        # ATR signals (volatility)
        atr = df['ATR_14'].iloc[index]
        atr_pct = atr / current_close * 100
        if atr_pct > 2:
            signals['ATR'] = 'high_volatility'
        elif atr_pct < 0.5:
            signals['ATR'] = 'low_volatility'
        else:
            signals['ATR'] = 'normal'
        
        # Calculate overall sentiment
        bullish_count = sum(1 for sig in signals.values() if sig == 'bullish')
        bearish_count = sum(1 for sig in signals.values() if sig == 'bearish')
        
        if bullish_count > bearish_count:
            return 'bullish', signals
        elif bearish_count > bullish_count:
            return 'bearish', signals
        else:
            return 'neutral', signals
