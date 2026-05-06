import requests, time, os
from datetime import datetime

BIRDEYE_API_KEY = os.getenv("BIRDEYE_API_KEY", "YOUR_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID")
SCAN_INTERVAL = 300
VOLUME_CHANGE_THRESHOLD = 200
PRICE_CHANGE_THRESHOLD = 50
HEADERS = {"X-API-KEY": BIRDEYE_API_KEY, "x-chain": "solana"}

def get_trending_tokens():
    url = "https://public-api.birdeye.so/defi/token_trending"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    return r.json()["data"]["tokens"]

def filter_hot_tokens(tokens):
    return [t for t in tokens if
        (t.get("volume24hChangePercent") or 0) >= VOLUME_CHANGE_THRESHOLD and
        (t.get("price24hChangePercent") or 0) >= PRICE_CHANGE_THRESHOLD and
        (t.get("liquidity") or 0) >= 50000]

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "Markdown"}, timeout=10)

def format_alert(t):
    return (f"🚨 *HOT TOKEN: {t['name']} (${t['symbol']})*\n"
            f"💰 Prix: `${t['price']:.8f}`\n"
            f"📈 Prix 24h: `+{t.get('price24hChangePercent',0):.1f}%`\n"
            f"🔥 Volume change: `+{t.get('volume24hChangePercent',0):.1f}%`\n"
            f"💧 Liquidité: `${t.get('liquidity',0):,.0f}`\n"
            f"🔗 https://birdeye.so/token/{t['address']}?chain=solana")

def main():
    print("🚀 Bot started")
    send_telegram("🤖 *Birdeye Alert Bot démarré!*\nSurveillance des tokens Solana en temps réel...")
    alerted = set()
    scan_count = 0
    while True:
        try:
            tokens = get_trending_tokens()
            hot = filter_hot_tokens(tokens)
            for t in hot:
                if t["address"] not in alerted:
                    send_telegram(format_alert(t))
                    alerted.add(t["address"])
                    print(f"✅ Alert: {t['symbol']} +{t.get('price24hChangePercent',0):.0f}%")
            scan_count += 1
            if scan_count % 12 == 0:
                alerted.clear()
            print(f"[{datetime.utcnow().strftime('%H:%M:%S')}] {len(tokens)} scanned, {len(hot)} hot")
            time.sleep(SCAN_INTERVAL)
        except Exception as e:
            print(f"❌ {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
