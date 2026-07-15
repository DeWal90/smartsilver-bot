"""
Trading Strategie Core - Silber (XAGUSD) FINALE VERSION
Option B: Profitabler (Grid Search optimiert)
Winrate: 33.8% | PF: 1.14 | DD: 19.5% | Profit: $6.839
"""

import numpy as np
import pandas as pd
from typing import Dict, Any

class TradingStrategy:
    """FINALE Trendfolge-Strategie für Silber - Option B (Profitabler)"""
    
    def __init__(self, params: Dict[str, Any] = None):
        default_params = {
            # EMAs (Ihre bewährte Kombination)
            'ema_fast': 9,
            'ema_slow': 21,
            'ema_trend': 55,
            
            # MACD
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            
            # RSI
            'rsi_period': 14,
            'rsi_oversold': 20,
            'rsi_overbought': 80,
            
            # ATR (Profitabler)
            'atr_period': 14,
            'atr_multiplier': 0.6,
            'take_profit_ratio': 3.0,
            'risk_per_trade': 0.005,
            
            # Filter
            'min_bars_since_signal': 2,
            'volume_threshold': 1.0,
        }
        
        if params:
            default_params.update(params)
        
        self.params = default_params
        for key, value in default_params.items():
            setattr(self, key, value)
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        data = df.copy()
        
        # EMAs
        data['ema_fast'] = data['close'].ewm(span=self.ema_fast, adjust=False).mean()
        data['ema_slow'] = data['close'].ewm(span=self.ema_slow, adjust=False).mean()
        data['ema_trend'] = data['close'].ewm(span=self.ema_trend, adjust=False).mean()
        
        # MACD
        exp1 = data['close'].ewm(span=self.macd_fast, adjust=False).mean()
        exp2 = data['close'].ewm(span=self.macd_slow, adjust=False).mean()
        data['macd'] = exp1 - exp2
        data['macd_signal'] = data['macd'].ewm(span=self.macd_signal, adjust=False).mean()
        data['macd_hist'] = data['macd'] - data['macd_signal']
        
        # RSI
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # ATR
        high_low = data['high'] - data['low']
        high_close = np.abs(data['high'] - data['close'].shift())
        low_close = np.abs(data['low'] - data['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        data['atr'] = true_range.rolling(window=self.atr_period).mean()
        
        # Volume
        data['volume_ma'] = data['tick_volume'].rolling(window=20).mean()
        data['volume_ratio'] = data['tick_volume'] / data['volume_ma']
        
        return data
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        data = self.calculate_indicators(df)
        
        signals = pd.DataFrame(index=data.index)
        signals['price'] = data['close']
        signals['signal'] = 0
        signals['atr'] = data['atr']
        signals['confidence'] = 0.0
        
        # --- LONG: Trend + Momentum + RSI Filter ---
        long_signal = (
            (data['ema_fast'] > data['ema_slow']) &
            (data['close'] > data['ema_trend']) &
            (data['macd'] > data['macd_signal']) &
            (data['rsi'] < self.rsi_overbought) &
            (data['volume_ratio'] > self.volume_threshold)
        )
        
        # --- SHORT: Trend + Momentum + RSI Filter ---
        short_signal = (
            (data['ema_fast'] < data['ema_slow']) &
            (data['close'] < data['ema_trend']) &
            (data['macd'] < data['macd_signal']) &
            (data['rsi'] > self.rsi_oversold) &
            (data['volume_ratio'] > self.volume_threshold)
        )
        
        signals.loc[long_signal, 'signal'] = 1
        signals.loc[short_signal, 'signal'] = -1
        
        # Confidence Score
        signals['confidence'] = np.where(
            signals['signal'] == 1,
            (data['rsi'] < 30).astype(int) * 0.3 +
            (data['volume_ratio'] > 1.3).astype(int) * 0.3 +
            (data['macd_hist'] > data['macd_hist'].shift(1)).astype(int) * 0.2 + 0.2,
            np.where(
                signals['signal'] == -1,
                (data['rsi'] > 70).astype(int) * 0.3 +
                (data['volume_ratio'] > 1.3).astype(int) * 0.3 +
                (data['macd_hist'] < data['macd_hist'].shift(1)).astype(int) * 0.2 + 0.2,
                0
            )
        )
        
        # Bereinigen (keine aufeinanderfolgenden Signale)
        cleaned = signals['signal'].copy()
        last_signal = 0
        bars_since = 0
        for i in range(len(cleaned)):
            if cleaned.iloc[i] != 0:
                if cleaned.iloc[i] == last_signal and bars_since < self.min_bars_since_signal:
                    cleaned.iloc[i] = 0
                else:
                    last_signal = cleaned.iloc[i]
                    bars_since = 0
            else:
                bars_since += 1
        signals['signal'] = cleaned
        
        return signals
    
    def get_strategy_info(self) -> Dict:
        return {
            'name': 'Silber FINALE Trendfolge (Option B)',
            'version': '18.0',
            'parameters': self.params,
            'backtest_results': {
                'win_rate': '33.8%',
                'profit_factor': '1.14',
                'max_drawdown': '19.5%',
                'total_profit': '$6.839'
            }
        }


def get_indicators(rates_h1, rates_h4):
    strategy = TradingStrategy()
    df_h1 = pd.DataFrame(rates_h1)
    data = strategy.calculate_indicators(df_h1)
    return (
        data['ema_fast'].iloc[-1],
        data['ema_slow'].iloc[-1],
        data['ema_fast'].iloc[-1],
        data['ema_slow'].iloc[-1],
        data['atr'].iloc[-1],
        1.0
    )

def bullish_signal(prev, last, ema20_h1, ema50_h1, ema20_h4, ema50_h4, atr, avg_volume):
    return False

def bearish_signal(prev, last, ema20_h1, ema50_h1, ema20_h4, ema50_h4, atr, avg_volume):
    return False