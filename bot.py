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


def build_clothing_advice(avg_temp: float, temp_diff: float, has_rain: bool, has_wind: bool) -> str:
    if avg_temp <= 5:
        base = "Bugün hava oldukça soğuk; kalın bir mont, bere ve atkı ile katmanlı giyinmen gün boyu üşümeni önler."
    elif avg_temp <= 11:
        base = "Gün boyunca serin bir hava hakim olacak; mont veya kalın bir kaban tercih etmen iyi olur."
    elif avg_temp <= 17:
        base = "Hava ne çok sıcak ne çok soğuk; hırka, sweatshirt veya hafif bir ceket gün için ideal bir denge sağlar."
    elif avg_temp <= 23:
        base = "Hava gayet keyifli ve ılık; tişört veya ince gömlek giyip yanına ince bir ceket ya da hırka alman yeterli."
    else:
        base = "Bugün hava sıcak olacak; ince, nefes alan ve açık renkli kıyafetler seçmen gün boyu rahat etmeni sağlar."

    extras = []
    if temp_diff >= 8:
        extras.append("Gün içinde sıcaklık belirgin şekilde değişecek; sabah ve akşam serinliğine karşı üzerine kolayca çıkarabileceğin bir kat almanı öneririm.")
    if has_rain:
        extras.append("Gün içinde yağış ihtimali görünüyor; su geçirmez bir dış giyim veya şemsiye almayı unutma.")
    if has_wind:
        extras.append("Rüzgar hissedilen sıcaklığı düşürebilir; rüzgar kesen bir ceket veya mont seçmek konforunu artırır.")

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

    avg_temp = (m_temp + e_temp) / 2
    temp_diff = abs(m_temp - e_temp)

    rain_expected = any(
        "rain" in (slot.get("weather", [{}])[0].get("main", "").lower())
        or slot.get("pop", 0) >= 0.4
        for slot in (morning, evening)
    )

    wind_expected = any(
        slot.get("wind", {}).get("speed", 0) >= 7.0
        for slot in (morning, evening)
    )

    advice = build_clothing_advice(avg_temp, temp_diff, rain_expected, wind_expected)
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
