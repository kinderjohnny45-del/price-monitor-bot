import requests
from bs4 import BeautifulSoup
import time
import json

# ===== НАЛАШТУВАННЯ =====
TOKEN = "8760743524:AAHsNDFCB_YNB5i8ehFHg78fKB8rVOUhk0o"
CHAT_ID = "702280736"
URL = "https://goodwine.com.ua/ua/delamain-xo-r7625/"
NAZVA = "Delamain XO 0.7л"
PEREVERKA_HV = 60  # перевірка кожні 60 хвилин
# ========================

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9",
    "Accept-Encoding": "identity",
}

def send_telegram(text):
    api_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(api_url, data={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "HTML"
        }, timeout=10)
    except Exception as e:
        print(f"Помилка Telegram: {e}")

def get_price():
    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "html.parser")
        for script in soup.find_all("script", {"type": "application/ld+json"}):
            try:
                data = json.loads(script.string)
                if data.get("@type") == "Product":
                    price = data.get("offers", {}).get("price")
                    if price:
                        return int(float(price))
            except:
                continue
        return None
    except Exception as e:
        print(f"Помилка сайту: {e}")
        return None

print("=" * 45)
print("  🤖 БОТ МОНІТОРИНГУ ЦІН ЗАПУЩЕНО")
print("=" * 45)
print(f"  📦 Товар: {NAZVA}")
print(f"  ⏱  Перевірка кожні {PEREVERKA_HV} хв")
print("=" * 45)

stara_tsina = get_price()

if stara_tsina:
    print(f"\n✅ Поточна ціна: {stara_tsina} грн")
    send_telegram(
        f"🤖 <b>Бот моніторингу запущено на сервері!</b>\n\n"
        f"📦 Товар: <b>{NAZVA}</b>\n"
        f"💰 Поточна ціна: <b>{stara_tsina} грн</b>\n"
        f"🔔 Працює 24/7 — повідомлю як ціна зміниться\n"
        f"⏱ Перевірка кожні {PEREVERKA_HV} хвилин"
    )
    print("📲 Стартове повідомлення надіслано в Telegram!")
else:
    print("⚠️  Не вдалось отримати ціну. Використовую запасну: 9600 грн")
    stara_tsina = 9600

print(f"\n⏳ Слідкую за ціною...\n")

while True:
    time.sleep(PEREVERKA_HV * 60)
    nova_tsina = get_price()

    if nova_tsina is None:
        print("⚠️  Не вдалось отримати ціну, спробую пізніше...")
        continue

    from datetime import datetime
    chas = datetime.now().strftime("%H:%M")

    if nova_tsina < stara_tsina:
        znuzhka = stara_tsina - nova_tsina
        vidsotok = round((znuzhka / stara_tsina) * 100)
        print(f"[{chas}] 🔥 ЗНИЖКА! {stara_tsina} → {nova_tsina} грн (-{vidsotok}%)")
        send_telegram(
            f"🔥 <b>ЗНИЖКА НА ТВІЙ ТОВАР!</b>\n\n"
            f"📦 {NAZVA}\n"
            f"💸 Було: <s>{stara_tsina} грн</s>\n"
            f"✅ Стало: <b>{nova_tsina} грн</b>\n"
            f"💰 Економія: <b>{znuzhka} грн (-{vidsotok}%)</b>\n\n"
            f"🛒 <a href=\"{URL}\">Купити зараз</a>"
        )
        stara_tsina = nova_tsina

    elif nova_tsina > stara_tsina:
        zrostannya = nova_tsina - stara_tsina
        print(f"[{chas}] 📈 Ціна зросла: {stara_tsina} → {nova_tsina} грн (+{zrostannya})")
        send_telegram(
            f"📈 Ціна зросла на <b>{NAZVA}</b>\n"
            f"Було: {stara_tsina} грн → Стало: <b>{nova_tsina} грн</b>"
        )
        stara_tsina = nova_tsina

    else:
        print(f"[{chas}] 😴 Ціна не змінилась: {nova_tsina} грн")
