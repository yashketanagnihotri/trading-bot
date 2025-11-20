import logging
import pandas as pd
import pandas_ta as ta
from backend.services.news_monitor import news_monitor

logger = logging.getLogger(__name__)

class StrategyEngine:
    def __init__(self):
        self.last_signal = None
        self.indicator_cache = {}
        self.cache_timestamp = 0

    def calculate_indicators(self, df: pd.DataFrame) -> dict:
        """
        Calculate technical indicators: Supertrend, RSI, ADX
        """
        try:
            # Supertrend
            supertrend = ta.supertrend(df['high'], df['low'], df['close'], length=10, multiplier=3)
            df['supertrend'] = supertrend['SUPERT_10_3.0']
            df['supertrend_direction'] = supertrend['SUPERTd_10_3.0']
            
            # RSI
            df['rsi'] = ta.rsi(df['close'], length=14)
            
            # ADX
            adx = ta.adx(df['high'], df['low'], df['close'], length=14)
            df['adx'] = adx['ADX_14']
            
            # Get latest values
            latest = df.iloc[-1]
            
            return {
                'supertrend_direction': latest['supertrend_direction'],
                'rsi': latest['rsi'],
                'adx': latest['adx'],
                'close': latest['close']
            }
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return None

    def generate_signal(self, market_data: pd.DataFrame) -> str:
        """
        Generate trading signal based on Multi-Factor Momentum Strategy + News Sentiment
        
        Returns: 'BUY_CE', 'BUY_PE', 'EXIT', or 'HOLD'
        """
        try:
            indicators = self.calculate_indicators(market_data)
            if not indicators:
                return 'HOLD'
            
            supertrend = indicators['supertrend_direction']
            rsi = indicators['rsi']
            adx = indicators['adx']
            
            # Get news sentiment
            news_sentiment = news_monitor.get_market_sentiment()
            
            # BUY CALL OPTION (CE) Signal
            # Conditions:
            # 1. Supertrend = Bullish (1)
            # 2. RSI > 50
            # 3. ADX > 25
            # 4. News Sentiment != Negative
            if (supertrend == 1 and 
                rsi > 50 and 
                adx > 25 and 
                news_sentiment != 'negative'):
                logger.info(f"BUY_CE signal: ST={supertrend}, RSI={rsi:.2f}, ADX={adx:.2f}, News={news_sentiment}")
                return 'BUY_CE'
            
            # BUY PUT OPTION (PE) Signal
            # Conditions:
            # 1. Supertrend = Bearish (-1)
            # 2. RSI < 50
            # 3. ADX > 25
            # 4. News Sentiment != Positive
            elif (supertrend == -1 and 
                  rsi < 50 and 
                  adx > 25 and 
                  news_sentiment != 'positive'):
                logger.info(f"BUY_PE signal: ST={supertrend}, RSI={rsi:.2f}, ADX={adx:.2f}, News={news_sentiment}")
                return 'BUY_PE'
            
            # EXIT Signal
            # Conditions:
            # 1. Supertrend reverses
            # 2. ADX falls below 25
            # 3. RSI crosses 50 in opposite direction
            elif adx < 25:
                logger.info(f"EXIT signal: Weak trend (ADX={adx:.2f})")
                return 'EXIT'
            
            return 'HOLD'
            
        except Exception as e:
            logger.error(f"Error generating signal: {e}")
            return 'HOLD'

strategy_engine = StrategyEngine()
