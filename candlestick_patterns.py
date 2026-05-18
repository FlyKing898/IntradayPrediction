import pandas as pd
import numpy as np

class CandlestickPatterns:
    """Detect candlestick patterns for intraday trading"""
    
    @staticmethod
    def is_hammer(df, index):
        """Detect Hammer pattern (Bullish reversal)"""
        if index < 2:
            return False
            
        body = abs(df['Close'].iloc[index] - df['Open'].iloc[index])
        lower_shadow = df['Low'].iloc[index] - min(df['Open'].iloc[index], df['Close'].iloc[index])
        upper_shadow = df['High'].iloc[index] - max(df['Open'].iloc[index], df['Close'].iloc[index])
        total_range = df['High'].iloc[index] - df['Low'].iloc[index]
        
        if total_range == 0:
            return False
            
        # Hammer criteria
        body_ratio = body / total_range
        lower_shadow_ratio = lower_shadow / total_range
        upper_shadow_ratio = upper_shadow / total_range
        
        # Body should be small (less than 30% of total range)
        # Lower shadow should be at least 2x the body
        # Upper shadow should be very small (less than 10% of total range)
        is_hammer = (body_ratio < 0.3 and 
                    lower_shadow_ratio >= 2 * body_ratio and 
                    upper_shadow_ratio < 0.1)
        
        return is_hammer
    
    @staticmethod
    def is_shooting_star(df, index):
        """Detect Shooting Star pattern (Bearish reversal)"""
        if index < 2:
            return False
            
        body = abs(df['Close'].iloc[index] - df['Open'].iloc[index])
        lower_shadow = df['Low'].iloc[index] - min(df['Open'].iloc[index], df['Close'].iloc[index])
        upper_shadow = df['High'].iloc[index] - max(df['Open'].iloc[index], df['Close'].iloc[index])
        total_range = df['High'].iloc[index] - df['Low'].iloc[index]
        
        if total_range == 0:
            return False
            
        # Shooting Star criteria
        body_ratio = body / total_range
        upper_shadow_ratio = upper_shadow / total_range
        lower_shadow_ratio = lower_shadow / total_range
        
        # Body should be small (less than 30% of total range)
        # Upper shadow should be at least 2x the body
        # Lower shadow should be very small (less than 10% of total range)
        is_shooting_star = (body_ratio < 0.3 and 
                           upper_shadow_ratio >= 2 * body_ratio and 
                           lower_shadow_ratio < 0.1)
        
        return is_shooting_star
    
    @staticmethod
    def detect_triangle_breakout(df, index, lookback=20):
        """Detect Triangle Breakout pattern"""
        if index < lookback + 5:
            return None
            
        recent_data = df.iloc[index-lookback:index+1]
        
        # Calculate highs and lows
        highs = recent_data['High'].values
        lows = recent_data['Low'].values
        
        # Check for converging trendlines (triangle formation)
        # Upper trendline: connecting highs
        # Lower trendline: connecting lows
        
        # Simple approach: check if range is contracting
        early_range = (highs[0] - lows[0]) / highs[0]
        late_range = (highs[-1] - lows[-1]) / highs[-1]
        
        if late_range >= early_range * 0.8:  # Not contracting enough
            return None
        
        # Check for breakout
        current_close = df['Close'].iloc[index]
        prev_close = df['Close'].iloc[index-1]
        current_high = df['High'].iloc[index]
        current_low = df['Low'].iloc[index]
        
        # Calculate average range of recent candles
        avg_range = np.mean([highs[i] - lows[i] for i in range(lookback)])
        
        # Bullish breakout: close above recent high with volume
        if current_close > max(highs[:-1]) and current_close > prev_close:
            return 'bullish'
        
        # Bearish breakout: close below recent low
        if current_close < min(lows[:-1]) and current_close < prev_close:
            return 'bearish'
        
        return None
    
    @staticmethod
    def detect_rising_flag(df, index, lookback=15):
        """Detect Rising Flag pattern (Bullish continuation)"""
        if index < lookback + 5:
            return None
            
        recent_data = df.iloc[index-lookback:index+1]
        
        # Check for pole (strong upward move)
        pole_start = index - lookback
        pole_end = index - 5
        pole_move = (df['Close'].iloc[pole_end] - df['Close'].iloc[pole_start]) / df['Close'].iloc[pole_start]
        
        if pole_move < 0.05:  # Need at least 5% move for pole
            return None
        
        # Check for flag (consolidation)
        flag_data = df.iloc[pole_end:index+1]
        flag_high = flag_data['High'].max()
        flag_low = flag_data['Low'].min()
        flag_range = (flag_high - flag_low) / flag_high
        
        # Flag should be relatively tight (less than 30% of pole)
        if flag_range > 0.3:
            return None
        
        # Check for breakout from flag
        current_close = df['Close'].iloc[index]
        prev_close = df['Close'].iloc[index-1]
        
        if current_close > flag_high and current_close > prev_close:
            return 'bullish'
        
        return None
    
    @staticmethod
    def detect_patterns(df, index):
        """Detect all patterns and return sentiment"""
        patterns = []
        
        # Single candle patterns
        if CandlestickPatterns.is_hammer(df, index):
            patterns.append(('Hammer', 'bullish'))
        
        if CandlestickPatterns.is_shooting_star(df, index):
            patterns.append(('Shooting Star', 'bearish'))
        
        # Multi-candle patterns
        triangle = CandlestickPatterns.detect_triangle_breakout(df, index)
        if triangle:
            patterns.append(('Triangle Breakout', triangle))
        
        flag = CandlestickPatterns.detect_rising_flag(df, index)
        if flag:
            patterns.append(('Rising Flag', flag))
        
        return patterns
    
    @staticmethod
    def get_pattern_sentiment(df, index):
        """Get overall sentiment from detected patterns"""
        patterns = CandlestickPatterns.detect_patterns(df, index)
        
        if not patterns:
            return None, []
        
        bullish_count = sum(1 for _, sentiment in patterns if sentiment == 'bullish')
        bearish_count = sum(1 for _, sentiment in patterns if sentiment == 'bearish')
        
        if bullish_count > bearish_count:
            return 'bullish', patterns
        elif bearish_count > bullish_count:
            return 'bearish', patterns
        else:
            return None, patterns
