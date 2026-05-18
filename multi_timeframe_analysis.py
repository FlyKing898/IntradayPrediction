import pandas as pd
from candlestick_patterns import CandlestickPatterns
from technical_indicators import TechnicalIndicators

class MultiTimeframeAnalysis:
    """Perform multi-timeframe analysis for intraday trading"""
    
    def __init__(self, higher_timeframe='30m', lower_timeframe='5m'):
        """
        Initialize multi-timeframe analyzer
        
        Args:
            higher_timeframe: Primary timeframe (30m or 1h)
            lower_timeframe: Confirmation timeframe (15m or 5m)
        """
        self.higher_timeframe = higher_timeframe
        self.lower_timeframe = lower_timeframe
    
    def analyze_single_timeframe(self, df):
        """Analyze a single timeframe and return sentiment"""
        if len(df) < 50:
            return None, {}, {}
        
        # Add technical indicators
        df_with_indicators = TechnicalIndicators.add_all_indicators(df)
        
        # Get pattern sentiment (latest candle)
        latest_index = len(df_with_indicators) - 1
        pattern_sentiment, patterns = CandlestickPatterns.get_pattern_sentiment(df_with_indicators, latest_index)
        
        # Get indicator sentiment
        indicator_sentiment, signals = TechnicalIndicators.get_indicator_sentiment(df_with_indicators, latest_index)
        
        # Combine sentiments
        sentiments = []
        if pattern_sentiment:
            sentiments.append(pattern_sentiment)
        if indicator_sentiment:
            sentiments.append(indicator_sentiment)
        
        if not sentiments:
            return None, patterns, signals
        
        # Determine overall sentiment for this timeframe
        bullish_count = sentiments.count('bullish')
        bearish_count = sentiments.count('bearish')
        
        if bullish_count > bearish_count:
            overall_sentiment = 'bullish'
        elif bearish_count > bullish_count:
            overall_sentiment = 'bearish'
        else:
            overall_sentiment = 'neutral'
        
        return overall_sentiment, patterns, signals
    
    def analyze_multi_timeframe(self, higher_df, lower_df):
        """
        Analyze both timeframes and confirm if they align
        
        Args:
            higher_df: DataFrame for higher timeframe (30m or 1h)
            lower_df: DataFrame for lower timeframe (15m or 5m)
        
        Returns:
            dict: Analysis results with sentiment and details
        """
        # Analyze higher timeframe
        higher_sentiment, higher_patterns, higher_signals = self.analyze_single_timeframe(higher_df)
        
        # Analyze lower timeframe
        lower_sentiment, lower_patterns, lower_signals = self.analyze_single_timeframe(lower_df)
        
        result = {
            'higher_timeframe': self.higher_timeframe,
            'lower_timeframe': self.lower_timeframe,
            'higher_sentiment': higher_sentiment,
            'lower_sentiment': lower_sentiment,
            'higher_patterns': higher_patterns,
            'lower_patterns': lower_patterns,
            'higher_signals': higher_signals,
            'lower_signals': lower_signals,
            'final_sentiment': None,
            'confidence': None
        }
        
        # Check if both timeframes agree
        if higher_sentiment and lower_sentiment:
            if higher_sentiment == lower_sentiment:
                result['final_sentiment'] = higher_sentiment
                result['confidence'] = 'high'
            else:
                # Timeframes disagree - no trade
                result['final_sentiment'] = 'neutral'
                result['confidence'] = 'low'
        elif higher_sentiment:
            # Only higher timeframe has signal
            result['final_sentiment'] = higher_sentiment
            result['confidence'] = 'medium'
        elif lower_sentiment:
            # Only lower timeframe has signal
            result['final_sentiment'] = lower_sentiment
            result['confidence'] = 'medium'
        else:
            # No signal from either timeframe
            result['final_sentiment'] = 'neutral'
            result['confidence'] = 'none'
        
        return result
    
    def get_trade_decision(self, higher_df, lower_df):
        """
        Get final trade decision based on multi-timeframe analysis
        
        Returns:
            str: 'Buy', 'Sell', or 'No Trade'
        """
        analysis = self.analyze_multi_timeframe(higher_df, lower_df)
        
        if analysis['final_sentiment'] == 'bullish' and analysis['confidence'] in ['high', 'medium']:
            return 'Buy', analysis
        elif analysis['final_sentiment'] == 'bearish' and analysis['confidence'] in ['high', 'medium']:
            return 'Sell', analysis
        else:
            return 'No Trade', analysis
