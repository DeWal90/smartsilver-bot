"""
SmartSilver - Telegram Notifier
XAG-Trading-System
MIT PROXY-UNTERSTÜTZUNG FÜR PYTHONANYWHERE
"""

import requests
import json
from datetime import datetime
from typing import Dict, Optional

class TelegramNotifier:
    """Telegram-Benachrichtigungen für SmartSilver Bot"""
    
    # === SMART SILVER TOKENS ===
    BOT_TOKEN = "8970726989:AAFpm6dkj1tV8dFDsCd_OHgXM5oeT_U6z2U"
    CHAT_ID = "5471916380"
    
    def __init__(self):
        self.bot_token = self.BOT_TOKEN
        self.chat_id = self.CHAT_ID
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        
        # PYTHONANYWHERE PROXY
        self.proxies = {
            'http': 'http://proxy.server:3128',
            'https': 'http://proxy.server:3128',
        }
    
    def send_message(self, text: str, parse_mode: str = 'HTML'):
        """Sendet eine Nachricht mit Proxy"""
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode
        }
        
        try:
            # Mit Proxy senden
            response = requests.post(url, data=data, timeout=10, proxies=self.proxies)
            if response.status_code == 200:
                return response
            else:
                print(f"❌ Telegram Error: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Telegram send failed: {e}")
            return None
    
    def send_startup_message(self):
        """Startmeldung"""
        message = f"""
🤖 <b>SmartSilver Bot gestartet!</b>
📁 <b>Projekt:</b> XAG-Trading-System
🌍 <b>Host:</b> PythonAnywhere

📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 Strategie: Trendfolge (Option B)
🎯 Symbol: XAGUSD (Silber)
⚙️  Risk/Trade: 0.5%
💰 Startkapital: $1.000

Status: <b>🟢 AKTIV</b>
        """
        return self.send_message(message)
    
    def send_shutdown_message(self):
        """Abschaltmeldung"""
        message = f"""
🛑 <b>SmartSilver Bot gestoppt!</b>

📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Status: <b>🔴 INAKTIV</b>
        """
        return self.send_message(message)
    
    def send_trade_signal(self, signal: Dict):
        """Sendet ein Trading-Signal"""
        direction_emoji = "🟢" if signal.get('direction') == 'BUY' else "🔴"
        
        message = f"""
{direction_emoji} <b>TRADING SIGNAL</b>

Symbol: {signal.get('symbol', 'XAGUSD')}
Direction: <b>{signal.get('direction', 'N/A')}</b>
Entry: {signal.get('entry', 0):.4f}
Stop Loss: {signal.get('stop_loss', 0):.4f}
Take Profit: {signal.get('take_profit', 0):.4f}
Confidence: {signal.get('confidence', 0):.1%}
Risk: {signal.get('risk_percent', 0):.2f}%

⏰ {datetime.now().strftime('%H:%M:%S')}
        """
        return self.send_message(message)
    
    def send_trade_result(self, result: Dict):
        """Sendet Trade-Ergebnis"""
        pnl = result.get('pnl', 0)
        pnl_emoji = '✅' if pnl > 0 else '❌'
        
        message = f"""
{pnl_emoji} <b>TRADE RESULT</b>

Symbol: {result.get('symbol', 'XAGUSD')}
Direction: {result.get('direction', 'N/A')}
Entry: {result.get('entry', 0):.4f}
Exit: {result.get('exit', 0):.4f}
P&L: <b>${pnl:.2f}</b>
P&L %: {result.get('pnl_percent', 0):.2f}%
Duration: {result.get('duration_hours', 0):.1f}h
Reason: {result.get('reason', 'N/A')}

⏰ {datetime.now().strftime('%H:%M:%S')}
        """
        return self.send_message(message)
    
    def send_daily_report(self, report: Dict):
        """Sendet täglichen Performance-Report"""
        win_rate = report.get('win_rate', 0)
        total_pnl = report.get('total_pnl', 0)
        
        message = f"""
📊 <b>DAILY PERFORMANCE REPORT</b>
📅 {datetime.now().strftime('%Y-%m-%d')}

Total Trades: {report.get('total_trades', 0)}
Win Rate: {win_rate:.1f}%
Total P&L: <b>${total_pnl:.2f}</b>
Best Trade: ${report.get('best_trade', 0):.2f}
Worst Trade: ${report.get('worst_trade', 0):.2f}
Current Drawdown: {report.get('drawdown', 0):.1f}%
Account Balance: ${report.get('balance', 0):.2f}
        """
        return self.send_message(message)
    
    def send_error(self, error: str):
        """Sendet Fehlermeldung"""
        message = f"""
⚠️ <b>FEHLER</b>

{error}

⏰ {datetime.now().strftime('%H:%M:%S')}
        """
        return self.send_message(message)


# ============================================================
# LEGACY-FUNKTION
# ============================================================

def send_telegram_message(text):
    """Legacy-Funktion"""
    notifier = TelegramNotifier()
    return notifier.send_message(text)