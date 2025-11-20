import pandas as pd
import pandas_ta as ta
import logging

logger = logging.getLogger(__name__)

class StrategyEngine:
    def __init__(self):
        self.rsi_period = 14
        self.adx_period = 14
        self.supertrend_length = 10
        self.supertrend_multiplier = 3.0

    def calculate_indicators(self, df: pd.DataFrame):
        """
        Calculates technical indicators using pandas_ta.
        Expects DataFrame with columns: 'open', 'high', 'low', 'close'.
        """
        try:
            # RSI
            df['rsi'] = ta.rsi(df['close'], length=self.rsi_period)
            
            # ADX
            adx = ta.adx(df['high'], df['low'], df['close'], length=self.adx_period)
            df = pd.concat([df, adx], axis=1) # ADX returns ADX, DMP, DMN columns
            
            # Supertrend
            st = ta.supertrend(df['high'], df['low'], df['close'], length=self.supertrend_length, multiplier=self.supertrend_multiplier)
            df = pd.concat([df, st], axis=1)
            
            return df
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return df

    def generate_signal(self, df: pd.DataFrame):
        """
        Generates BUY/SELL signals based on the latest data.
        Returns: 'BUY_CE', 'BUY_PE', 'EXIT', or None.
        """
        if df.empty:
            return None
            
        last_row = df.iloc[-1]
        
        # Extract indicator values (column names might vary based on pandas_ta output)
        # Supertrend usually returns 'SUPERT_l_m' and 'SUPERTd_l_m' (direction)
        st_col = f"SUPERT_{self.supertrend_length}_{self.supertrend_multiplier}"
        st_dir_col = f"SUPERTd_{self.supertrend_length}_{self.supertrend_multiplier}"
        adx_col = f"ADX_{self.adx_period}"
        
        rsi = last_row.get('rsi')
        adx = last_row.get(adx_col)
        st_dir = last_row.get(st_dir_col) # 1 for Bullish, -1 for Bearish
        
        if rsi is None or adx is None or st_dir is None:
            return None

        # Strategy Logic
        # Buy CE: Supertrend Bullish (1) + RSI > 50 + ADX > 25
        if st_dir == 1 and rsi > 50 and adx > 25:
            return "BUY_CE"
            
        # Buy PE: Supertrend Bearish (-1) + RSI < 50 + ADX > 25
        elif st_dir == -1 and rsi < 50 and adx > 25:
            return "BUY_PE"
            
        return None

strategy_engine = StrategyEngine()
