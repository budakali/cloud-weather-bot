import os
import requests

OPENWEATHER_API_KEY = os.environ["OPENWEATHER_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
USERS_API_URL = os.environ["USERS_API_URL"]
FALLBACK_CHAT_ID = os.environ.get("CHAT_ID")


def fetch_users():
    resp = requests.get(USERS_API_URL, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("users"), list):
        return data["users"]
    return []


def fetch_forecast(city):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
        "lang": "tr",
    }
    resp = requests.get(url, params=params, timeout=20)
    resp.raise_for_status()
    return resp.json()


def pick_slot(items, target_hours):
    for item in items:
        dt_txt = item.get("dt_txt", "")
        if any(dt_txt.endswith(f"{h:02d}:00:00") for h in target_hours):
            return item
    return items[0] if items else None


def outfit_advice(morning_temp, evening_temp, rain_expected):
    avg_temp = (morning_temp + evening_temp) / 2
    diff = morning_temp - evening_temp

    if avg_temp < 8:
        base = "Kalın mont, kazak ve kapalı ayakkabı tercih et."
    elif avg_temp < 15:
        base = "Ceket veya triko ile uzun kollu üst giy."
    elif avg_temp < 22:
        base = "Hafif hırka/gömlek ve rahat pantolon uygun olur."
    else:
        base = "İnce ve nefes alan kıyafetler seç."

    extras = []
    if diff >= 6:
        extras.append("Akşam serinleyeceği için yanına ekstra kat al.")
    elif diff <= -6:
        extras.append("Sabah serin, akşam daha ılık; katmanlı giyin.")
    if rain_expected:
        extras.append("Yağış ihtimali var, su geçirmez üst veya şemsiye bulundur.")

    return " ".join([base] + extras)


def build_message(city, forecast_data):
    entries = forecast_data.get("list", [])
    morning = pick_slot(entries, [6, 9, 12])
    evening = pick_slot(entries, [18, 21])

    if not morning or not evening:
        return f"📍 {city}: Tahmin verisi alınamadı."

    m_temp = morning["main"]["temp"]
    m_desc = morning["weather"][0]["description"]
    e_temp = evening["main"]["temp"]
    e_desc = evening["weather"][0]["description"]

    rain_expected = any(
        "rain" in (slot.get("weather", [{}])[0].get("main", "").lower())
        or slot.get("pop", 0) >= 0.4
        for slot in (morning, evening)
    )

    advice = outfit_advice(m_temp, e_temp, rain_expected)
    return (
        f"🌤️ *{city} Günlük Hava ve Kıyafet Önerisi*\n\n"
        f"🌅 *Sabah ({morning['dt_txt'][11:16]}):* {m_temp:.1f}°C — {m_desc}\n"
        f"🌆 *Akşam ({evening['dt_txt'][11:16]}):* {e_temp:.1f}°C — {e_desc}\n\n"
        f"👕 *Öneri:* {advice}"
    )


def send_telegram(chat_id, text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
    }
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()


def main():
    users = fetch_users()
    if not users and FALLBACK_CHAT_ID:
        users = [{"chat_id": FALLBACK_CHAT_ID, "city": "Isparta"}]

    cache = {}
    for user in users:
        chat_id = str(user.get("chat_id", "")).strip()
        city = str(user.get("city", "")).strip()
        if not chat_id or not city:
            continue
        if city not in cache:
            cache[city] = fetch_forecast(city)
        message = build_message(city, cache[city])
        send_telegram(chat_id, message)


if __name__ == "__main__":
    main()
