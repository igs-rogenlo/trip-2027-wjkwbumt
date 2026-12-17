# 在每日卡片加入「今天的交通」：Google 地圖路線、Grab 叫車、Klook 接送機
# 座標來源：OpenStreetMap Nominatim（2026/12/17 查詢）
import html, re, urllib.parse
from urllib.parse import quote

P = {  # 名稱: (緯度, 經度)
    "Alona Royal Palm": (9.5543978, 123.7723326),
    "邦勞機場": (9.5776730, 123.7733382),
    "Alona 海灘": (9.5484479, 123.7733915),
    "Bohol South Beach Hotel": (9.5463119, 123.7558751),
    "Makati Diamond Residences": (14.5538942, 121.0208837),
    "Greenbelt": (14.5529988, 121.0214001),
    "Legazpi Airbnb": (14.5540735, 121.0167423),
    "NAIA 第 3 航廈": (14.5192261, 121.0137547),
    "聖奧古斯丁教堂": (14.5889053, 120.9753570),
    "聖地牙哥堡": (14.5944616, 120.9700900),
    "Binondo 教堂": (14.6002054, 120.9746985),
}
GRAB_NAME = {"Alona Royal Palm": "Alona Royal Palm Resort, Panglao", "邦勞機場": "Bohol-Panglao International Airport",
             "Bohol South Beach Hotel": "Bohol South Beach Hotel, Panglao", "Makati Diamond Residences": "Makati Diamond Residences, Legaspi St, Makati",
             "NAIA 第 3 航廈": "NAIA Terminal 3", "Legazpi Airbnb": "Legazpi Active Park, Makati", "聖奧古斯丁教堂": "San Agustin Church, Intramuros", "Binondo 教堂": "Binondo Church, Manila"}
KLOOK = "https://www.klook.com/zh-TW/airport-transfers/service/tag-boholpanglao-international-airport/"

def ll(n): return "%.7f,%.7f" % P[n]
def gmap(a, b, mode): return f"https://www.google.com/maps/dir/?api=1&origin={ll(a)}&destination={ll(b)}&travelmode={mode}"
def gmap_name(a, b, mode): return f"https://www.google.com/maps/dir/?api=1&origin={quote(a)}&destination={quote(b)}&travelmode={mode}"
def grab(b):
    lat, lng = P[b]
    dp = f"grab://open?screenType=BOOKING&dropOffLatitude={lat:.7f}&dropOffLongitude={lng:.7f}&dropOffAddress={quote(GRAB_NAME[b])}"
    return "https://grab.onelink.me/2695613898?af_dp=" + quote(dp, safe="") + "&af_web_dp=" + quote("https://www.grab.com/ph/transport/", safe="")

def leg(title, note, links):
    e = html.escape
    a = "".join(f'<a class="btn sm{" primary" if i == 0 else ""}" href="{e(u)}" target="_blank" rel="noopener" aria-label="{e(title)}：{e(t)}（另開新分頁）">{e(t)}</a>' for i, (t, u) in enumerate(links))
    n = f'<span class="mv-note">{e(note)}</span>' if note else ""
    return f'<li><span class="mv-t">{e(title)}</span>{n}<span class="mv-a">{a}</span></li>'

DAYS = {
 "d0205": [
   leg("邦勞機場 → Alona Royal Palm", "可先在 Klook 預約接機（一台車 NT$228 起），或到了再叫 Grab", [("開車路線", gmap("邦勞機場", "Alona Royal Palm", "driving")), ("Grab 叫車", grab("Alona Royal Palm")), ("Klook 接機", KLOOK)]),
   leg("飯店 → Alona 海灘（晚餐）", "走路約 700 公尺", [("走路路線", gmap("Alona Royal Palm", "Alona 海灘", "walking"))]),
   leg("（國內線若是菲律賓航空）NAIA 第 3 → 第 2 航廈", "依機票上的航廈為準", [("開車路線", gmap_name("NAIA Terminal 3", "NAIA Terminal 2", "driving"))]),
 ],
 "d0206": [
   leg("05:30 飯店接送", "一日遊業者到飯店接；不接送時改去 Bohol South Beach Hotel 海灘集合", [("集合點路線", gmap("Alona Royal Palm", "Bohol South Beach Hotel", "driving")), ("Grab 叫車", grab("Bohol South Beach Hotel"))]),
   leg("飯店 → Alona 海灘（晚餐）", "", [("走路路線", gmap("Alona Royal Palm", "Alona 海灘", "walking"))]),
 ],
 "d0207": [
   leg("飯店 → Alona 海灘（晚餐）", "白天由一日遊包車接送", [("走路路線", gmap("Alona Royal Palm", "Alona 海灘", "walking"))]),
 ],
 "d0208": [
   leg("飯店 → 邦勞機場（15:15 前到）", "退房後行李先寄櫃台；可用 Klook 預約送機", [("開車路線", gmap("Alona Royal Palm", "邦勞機場", "driving")), ("Grab 叫車", grab("邦勞機場")), ("Klook 送機", KLOOK)]),
   leg("馬尼拉機場 → Airbnb（Legazpi 公園一帶）", "目前先指到房源所在的 Legazpi 公園；訂好後在 Grab 把目的地改成房東給的大樓地址", [("Grab 叫車", grab("Legazpi Airbnb")), ("開車路線", gmap("NAIA 第 3 航廈", "Legazpi Airbnb", "driving"))]),
   leg("住處 → Greenbelt（晚餐）", "走路約 10 分鐘", [("走路路線", gmap("Legazpi Airbnb", "Greenbelt", "walking"))]),
 ],
 "d0209": [
   leg("住處 → Greenbelt（晚餐）", "白天由大雅台私人團接送（在大樓門口上車）", [("走路路線", gmap("Legazpi Airbnb", "Greenbelt", "walking"))]),
 ],
 "d0210": [
   leg("住處 → 王城區（聖奧古斯丁教堂）", "中午 12 點退房，行李照房東約定寄放", [("Grab 叫車", grab("聖奧古斯丁教堂")), ("開車路線", gmap("Legazpi Airbnb", "聖奧古斯丁教堂", "driving"))]),
   leg("聖奧古斯丁教堂 → 聖地牙哥堡", "王城區內走路", [("走路路線", gmap("聖奧古斯丁教堂", "聖地牙哥堡", "walking"))]),
   leg("聖地牙哥堡 → 唐人街（Binondo 教堂）", "可走過 Jones Bridge，或叫 Grab", [("走路路線", gmap("聖地牙哥堡", "Binondo 教堂", "walking")), ("Grab 叫車", grab("Binondo 教堂"))]),
   leg("唐人街 → 住處拿行李", "", [("Grab 叫車", grab("Legazpi Airbnb")), ("開車路線", gmap("Binondo 教堂", "Legazpi Airbnb", "driving"))]),
   leg("住處 → NAIA 第 3 航廈（20:30 前到）", "傍晚很塞車，建議 19:00 前出發", [("Grab 叫車", grab("NAIA 第 3 航廈")), ("開車路線", gmap("Legazpi Airbnb", "NAIA 第 3 航廈", "driving"))]),
 ],
}

p = "index.html"; s = open(p, encoding="utf-8").read()
s = re.sub(r'\n?<div class="moves">.*?</div><!--/moves-->', "", s, flags=re.S)  # 可重跑：先移除舊的
for day, legs in DAYS.items():
    a = s.index(f'<article class="ticket" id="{day}"'); b = s.index("</article>", a)
    end = s.rindex("</div>", a, b)  # .body 的結尾
    block = '\n<div class="moves"><p class="lbl">今天的交通</p><ul class="mv">' + "".join(legs) + "</ul></div><!--/moves-->\n  "
    s = s[:end] + block + s[end:]

css = """.moves{margin:12px 0 0;border-top:1px dashed var(--line);padding-top:6px}
.mv{list-style:none;margin:4px 0 0;padding:0}
.mv li{padding:8px 0;border-top:1px dotted var(--line)}
.mv li:first-child{border-top:0}
.mv-t{display:block;font-weight:700;font-size:15px}
.mv-note{display:block;font-size:13px;color:var(--muted)}
.mv-a{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.btn.sm{font-size:14px;padding:6px 12px}
"""
if ".moves{" not in s:
    s = s.replace("details{background", css + "details{background", 1)
s = s.replace("<p class=\"fnote\">為什麼不是最便宜的：", "<p class=\"fnote\">為什麼這兩間性價比最好：")
open(p, "w", encoding="utf-8").write(s)
print("交通按鈕已加入：", sum(len(v) for v in DAYS.values()), "段")
