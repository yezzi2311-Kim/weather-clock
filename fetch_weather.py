"""抓 Open-Meteo 天氣寫成 weather.json（舊 iPad 的憑證太舊，無法直連 Open-Meteo）。地點清單讀自 index.html。"""
import json, re, sys, time, urllib.request
html = open("index.html", encoding="utf-8").read()
places = json.loads(re.search(r"var PL=(\[\[.*?\]\]);", html).group(1).replace("'", '"'))
url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(p[1]) for p in places)
       + "&longitude=" + ",".join(str(p[2]) for p in places)
       + "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,is_day"
       "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
       "&timezone=Asia%2FTaipei&forecast_days=4")
for n in range(4):
    try:
        data = json.load(urllib.request.urlopen(sys.argv[1] if len(sys.argv) > 1 else url, timeout=30))
        break
    except OSError as e:
        print("retry", e)
        if n == 3:
            raise
        time.sleep(10 * (n + 1))
assert len(data) == len(places)
at = int(time.time() * 1000)
out = [{"at": at, "current": d["current"], "daily": d["daily"]} for d in data]
json.dump(out, open("weather.json", "w"), separators=(",", ":"))
