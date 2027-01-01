"""抓 Open-Meteo 天氣和空氣品質寫成 weather.json（舊 iPad 的憑證太舊，無法直連 Open-Meteo）。地點清單讀自 index.html。"""
import json, re, time, urllib.request

def get(url, tries):
    for n in range(tries):
        try:
            return json.load(urllib.request.urlopen(url, timeout=30))
        except OSError as e:
            print("retry", e)
            if n == tries - 1:
                raise
            time.sleep(10 * (n + 1))

html = open("index.html", encoding="utf-8").read()
places = json.loads(re.search(r"var PL=(\[\[.*?\]\]);", html).group(1).replace("'", '"'))
query = re.search(r"q='(current=.*?)'", html).group(1)
where = "latitude=" + ",".join(str(p[1]) for p in places) + "&longitude=" + ",".join(str(p[2]) for p in places)
data = get("https://api.open-meteo.com/v1/forecast?" + where + "&" + query, 4)
assert len(data) == len(places)
try:  # 空氣品質抓不到時不影響天氣
    air = get("https://air-quality-api.open-meteo.com/v1/air-quality?" + where + "&current=us_aqi,pm2_5&timezone=Asia%2FTaipei", 2)
    assert len(air) == len(places)
except Exception as e:
    print("::warning::air quality failed:", repr(e))
    air = [{}] * len(places)
at = int(time.time() * 1000)
out = [{"at": at, "current": d["current"], "daily": d["daily"], "hourly": d["hourly"], "aq": a.get("current")}
       for d, a in zip(data, air)]
json.dump(out, open("weather.json", "w"), separators=(",", ":"))
