"""
SmartSilver Live Trading Bot - Render.com Version
Verwendet Yahoo Finance
XAGUSD (Silber) - Trendfolge Strategie
24/7 Betrieb auf Render.com
"""

import sys
import time
import json
import os
from datetime import datetime, timedelta
import yfinance as yf
import requests

# ============================================================
# TELEGRAM NOTIFIER (Token aus Umgebungsvariablen)
# ============================================================

class TelegramNotifier:
    """Telegram Notifier für Render.com - Token aus ENV"""
    
    @staticmethod
    def get_token():
        """Holt Token aus Umgebungsvariablen"""
        token = os.environ.get('TELEGRAM_TOKEN')
        if not token:
            print("⚠️ TELEGRAM_TOKEN nicht in Umgebungsvariablen gefunden!")
            print("💡 Bitte in Render Dashboard unter Environment Variables hinzufügen")
            return None
        return token
    
    CHAT_ID = "5471916380"
    
    @staticmethod
    def send_message(text, parse_mode='HTML'):
        try:
            token = TelegramNotifier.get_token()
            if not token:
                return False
            
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            data = {
                "chat_id": TelegramNotifier.CHAT_ID,
                "text": text,
                "parse_mode": parse_mode
            }
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                print("✅ Telegram Nachricht gesendet")
                return True
            else:
                print(f"❌ Telegram Error: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Telegram send failed: {e}")
            return False


# Importiere Strategie
from strategy_core import TradingStrategy


class SmartSilverBot:
    """Live Trading Bot - Render.com Version"""
    
    def __init__(self):
        self.name = "SmartSilver"
        self.project = "XAG-Trading-System"
        self.symbol = "GC=F"      # Gold (zuverlässig)
        self.timeframe = "1h"
        self.initial_balance = 1000
        
        # FINALE PARAMETER (Option B)
        self.params = {
            'ema_fast': 9,
            'ema_slow': 21,
            'ema_trend': 55,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'rsi_period': 14,
            'rsi_oversold': 20,
            'rsi_overbought': 80,
            'atr_period': 14,
            'atr_multiplier': 0.6,
            'take_profit_ratio': 3.0,
            'risk_per_trade': 0.005,
            'min_bars_since_signal': 2,
            'volume_threshold': 1.0,
        }
        
        self.strategy = TradingStrategy(self.params)
        self.running = False
        self.last_signal_time = None
    
    def get_data(self):
        """Holt Daten von Yahoo Finance"""
        try:
            print(f"📊 Hole Daten für {self.symbol}...")
            ticker = yf.Ticker(self.symbol)
            df = ticker.history(period="60d", interval=self.timeframe)
            
            if df.empty:
                print("⚠️ Keine Daten")
                return None
            
            df = df.rename(columns={
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'tick_volume'
            })
            
            print(f"✅ {len(df)} Bars geladen")
            return df
            
        except Exception as e:
            print(f"❌ Fehler: {e}")
            return None
    
    def start(self):
        """Startet den Bot"""
        print(f"\n{'='*60}")
        print(f"🤖 {self.name} - {self.project}")
        print(f"{'='*60}")
        print(f"💰 Startkapital: ${self.initial_balance:,}")
        print("Bot wird gestartet (Render.com)...")
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Prüfe Telegram Token
        token = TelegramNotifier.get_token()
        if token:
            TelegramNotifier.send_message("🚀 <b>SmartSilver Bot startet auf Render.com!</b>")
        else:
            print("⚠️ Kein Telegram Token gefunden - Nachrichten werden nicht gesendet")
        
        self.running = True
        print("\n✅ SmartSilver läuft auf Render.com...")
        print("📱 Telegram-Benachrichtigungen aktiviert\n")
        
        try:
            while self.running:
                self._run_cycle()
                time.sleep(300)  # 5 Minuten
        except KeyboardInterrupt:
            print("\n\n⏹️ Bot wird beendet...")
        finally:
            self.shutdown()
    
    def _run_cycle(self):
        """Führt einen Zyklus aus"""
        try:
            df = self.get_data()
            if df is None or df.empty:
                return
            
            signals = self.strategy.generate_signals(df)
            current_signal = signals.iloc[-1]
            
            if current_signal['signal'] != 0:
                if self.last_signal_time != signals.index[-1]:
                    self.last_signal_time = signals.index[-1]
                    self._execute_signal(current_signal)
            
        except Exception as e:
            print(f"❌ Fehler: {e}")
    
    def _execute_signal(self, signal):
        """Führt Signal aus"""
        direction = "BUY" if signal['signal'] == 1 else "SELL"
        
        print(f"\n📊 SIGNAL: {direction} @ {signal['price']:.4f}")
        
        message = f"""
{direction} SIGNAL

Symbol: XAGUSD (Silber)
Entry: {signal['price']:.4f}
SL: {signal['stop_loss']:.4f}
TP: {signal['take_profit']:.4f}
Risk: 0.5%
⏰ {datetime.now().strftime('%H:%M:%S')}
        """
        TelegramNotifier.send_message(message)
    
    def shutdown(self):
        """Fährt Bot herunter"""
        self.running = False
        TelegramNotifier.send_message("🛑 <b>SmartSilver Bot gestoppt</b>")
        print("\n🛑 SmartSilver Bot heruntergefahren")


if __name__ == "__main__":
    bot = SmartSilverBot()
    bot.start()