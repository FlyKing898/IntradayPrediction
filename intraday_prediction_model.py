import pandas as pd
from candlestick_patterns import CandlestickPatterns
from technical_indicators import TechnicalIndicators
from multi_timeframe_analysis import MultiTimeframeAnalysis

class IntradayPredictionModel:
    """
    Intraday Trading Prediction Model with Three-Level Validation
    
    Level 1: Candlestick patterns on 30min/1hr timeframe
    Level 2: Technical indicators (SMA, EMA, RSI, ADR, ATR, VWAP)
    Level 3: Multi-timeframe confirmation (15min/5min)
    """
    
    def __init__(self, higher_timeframe='30m', lower_timeframe='5m'):
        """
        Initialize the prediction model
        
        Args:
            higher_timeframe: Primary timeframe for analysis (30m or 1h)
            lower_timeframe: Confirmation timeframe (15m or 5m)
        """
        self.higher_timeframe = higher_timeframe
        self.lower_timeframe = lower_timeframe
        self.mtf_analyzer = MultiTimeframeAnalysis(higher_timeframe, lower_timeframe)
    
    def level1_validation(self, df):
        """
        First Level Validation: Candlestick patterns on higher timeframe
        
        Args:
            df: DataFrame with OHLCV data
        
        Returns:
            tuple: (sentiment, patterns_detected)
        """
        if len(df) < 20:
            return None, []
        
        latest_index = len(df) - 1
        sentiment, patterns = CandlestickPatterns.get_pattern_sentiment(df, latest_index)
        
        return sentiment, patterns
    
    def level2_validation(self, df):
        """
        Second Level Validation: Technical indicators on higher timeframe
        
        Args:
            df: DataFrame with OHLCV data
        
        Returns:
            tuple: (sentiment, indicator_signals)
        """
        if len(df) < 50:
            return None, {}
        
        df_with_indicators = TechnicalIndicators.add_all_indicators(df)
        latest_index = len(df_with_indicators) - 1
        sentiment, signals = TechnicalIndicators.get_indicator_sentiment(df_with_indicators, latest_index)
        
        return sentiment, signals
    
    def level3_validation(self, higher_df, lower_df):
        """
        Third Level Validation: Multi-timeframe confirmation
        
        Args:
            higher_df: DataFrame for higher timeframe
            lower_df: DataFrame for lower timeframe
        
        Returns:
            dict: Multi-timeframe analysis results
        """
        return self.mtf_analyzer.analyze_multi_timeframe(higher_df, lower_df)
    
    def predict(self, higher_df, lower_df):
        """
        Complete prediction with three-level validation
        
        Args:
            higher_df: DataFrame for higher timeframe (30m or 1h)
            lower_df: DataFrame for lower timeframe (15m or 5m)
        
        Returns:
            dict: Complete prediction results with trade decision
        """
        # Level 1: Candlestick patterns
        level1_sentiment, level1_patterns = self.level1_validation(higher_df)
        
        # Level 2: Technical indicators
        level2_sentiment, level2_signals = self.level2_validation(higher_df)
        
        # Level 3: Multi-timeframe confirmation
        level3_results = self.level3_validation(higher_df, lower_df)
        
        # Combine all levels for final decision
        prediction = {
            'level1': {
                'sentiment': level1_sentiment,
                'patterns': level1_patterns
            },
            'level2': {
                'sentiment': level2_sentiment,
                'signals': level2_signals
            },
            'level3': level3_results,
            'final_decision': None,
            'confidence_score': 0
        }
        
        # Calculate confidence score
        confidence_points = 0
        max_points = 3
        
        if level1_sentiment:
            confidence_points += 1
        if level2_sentiment:
            confidence_points += 1
        if level3_results['final_sentiment']:
            confidence_points += 1
        
        prediction['confidence_score'] = confidence_points / max_points
        
        # Count bullish/bearish indicators in level 2
        bullish_indicators = sum(1 for sig in level2_signals.values() if sig == 'bullish')
        bearish_indicators = sum(1 for sig in level2_signals.values() if sig == 'bearish')
        
        # Determine final trade decision - STRICT CRITERIA FOR HIGH QUALITY TRADES
        # All three levels MUST agree with high confidence
        if (level1_sentiment == level2_sentiment == level3_results['final_sentiment'] 
            and level1_sentiment in ['bullish', 'bearish']
            and level3_results['confidence'] == 'high'
            and prediction['confidence_score'] >= 0.8
            and (bullish_indicators >= 3 if level1_sentiment == 'bullish' else bearish_indicators >= 3)):
            prediction['final_decision'] = 'Buy' if level1_sentiment == 'bullish' else 'Sell'
        else:
            prediction['final_decision'] = 'No Trade'
        
        return prediction
    
    def get_summary(self, prediction):
        """
        Get a human-readable summary of the prediction
        
        Args:
            prediction: Prediction dictionary from predict() method
        
        Returns:
            str: Formatted summary
        """
        summary = f"""
=== Intraday Trading Prediction Summary ===

Final Decision: {prediction['final_decision']}
Confidence Score: {prediction['confidence_score']:.2%}

--- Level 1: Candlestick Patterns ---
Sentiment: {prediction['level1']['sentiment'] or 'None'}
Patterns Detected: {', '.join([p[0] for p in prediction['level1']['patterns']]) if prediction['level1']['patterns'] else 'None'}

--- Level 2: Technical Indicators ---
Sentiment: {prediction['level2']['sentiment'] or 'None'}
Key Signals:
"""
        for indicator, signal in prediction['level2']['signals'].items():
            summary += f"  {indicator}: {signal}\n"
        
        summary += f"""
--- Level 3: Multi-Timeframe Confirmation ---
Higher Timeframe ({prediction['level3']['higher_timeframe']}): {prediction['level3']['higher_sentiment'] or 'None'}
Lower Timeframe ({prediction['level3']['lower_timeframe']}): {prediction['level3']['lower_sentiment'] or 'None'}
Final Sentiment: {prediction['level3']['final_sentiment'] or 'None'}
Confidence: {prediction['level3']['confidence'] or 'None'}
"""
        return summary
