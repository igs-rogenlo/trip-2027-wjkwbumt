# 產生住宿區 HTML，取代 index.html 中 <h2 id="stay"> 到 <h2 id="tours"> 之間的內容
# 資料：2026/12/17 實查（Booking／Agoda／Trip.com／Hotels.com 全清單＋Google 飯店逐家比價）；12/18 改首選為 Shas、拿掉每晚超過 NT$5,000 的選項
import html, re, urllib.parse

PG = dict(cin="2027-02-05", cout="2027-02-08", n=3)
MK = dict(cin="2027-02-08", cout="2027-02-10", n=2)

def bk(slug, d): return f"https://www.booking.com/hotel/ph/{slug}.zh-tw.html?checkin={d['cin']}&checkout={d['cout']}&group_adults=2&no_rooms=1&group_children=0"
def bks(q, d): return f"https://www.booking.com/searchresults.zh-tw.html?ss={urllib.parse.quote_plus(q)}&checkin={d['cin']}&checkout={d['cout']}&group_adults=2&no_rooms=1&group_children=0"
def ag(slug, city, d): return f"https://www.agoda.com/zh-tw/{slug}/hotel/{city}.html?checkIn={d['cin']}&checkOut={d['cout']}&rooms=1&adults=2&children=0"
def gg(q): return "https://www.google.com/travel/search?hl=zh-TW&gl=tw&curr=TWD&q=" + urllib.parse.quote(q)
def ab(room, d): return f"https://www.airbnb.com.tw/rooms/{room}?check_in={d['cin']}&check_out={d['cout']}&adults=2"
def mp(q): return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote_plus(q)
TRIP_PG = "https://tw.trip.com/hotels/list?city=35804&checkin=2027-02-05&checkout=2027-02-08&adult=2&crn=1&curr=TWD"
TRIP_MK = "https://tw.trip.com/hotels/list?city=62744&checkin=2027-02-08&checkout=2027-02-10&adult=2&crn=1&curr=TWD"

def card(h, pick=False):
    e = html.escape
    prices = h.get("prices", [])
    low = min(prices, key=lambda t: t[1]) if prices else None
    out = [f'<section class="stay{" pick" if pick else ""}">', f'<h4>{e(h["name"])}' + (f'<span class="badge{" ok" if h.get("ok") else ""}">{e(h["tag"])}</span>' if h.get("tag") else "") + "</h4>"]
    out.append(f'<p class="why">{e(h["why"])}</p>')
    if low:
        out.append(f'<p class="per">每晚 NT${low[1]:,} 起 <small>{e(low[0])}・含稅{("・" + e(h["note"])) if h.get("note") else ""}</small></p>')
    out.append(f'<ul class="chips meta"><li>{e(h["dist"])}</li></ul>')
    out.append('<p class="lbl">評分（住過才能評的平台＋Google 參考）</p><ul class="chips">' + "".join(f"<li>{e(p)} <b>{e(s)}</b>（{e(c)} 則）</li>" for p, s, c in h["rates"]) + "</ul>")
    if prices:
        out.append('<p class="lbl">每晚價格比較</p><ul class="chips">' + "".join(
            (f'<li class="low">{e(p)} <b>{v:,}</b> <em>最低</em></li>' if (p, v) == low else f"<li>{e(p)} <b>{v:,}</b></li>") for p, v in sorted(prices, key=lambda t: t[1])) + "</ul>")
    if h.get("extra"): out.append(f'<p class="why small">{e(h["extra"])}</p>')
    out.append('<div class="actions">' + "".join(f'<a class="btn{" primary" if i == 0 else ""}" href="{e(u)}" target="_blank" rel="noopener" aria-label="{e(h["name"])}：{e(t)}（另開新分頁）">{e(t)}</a>' for i, (t, u) in enumerate(h["links"])) + "</div>")
    out.append("</section>")
    return "\n".join(out)

def mini(rows):
    e = html.escape
    return '<table class="cmp">' + "".join(f'<tr><th>{e(a)}</th><td>{e(b)}</td><td class="n">{e(c)}</td></tr>' for a, b, c in rows) + "</table>"

P0 = [
 dict(name="Shas Resort", tag="已訂", ok=True, why="新的小型度假村，大泳池、房間有陽台。住客最常稱讚安靜、床好睡、員工親切；櫃台 24 小時有人，2/6 清晨接送和晚上叫嘟嘟車都方便。過年沒有加價。選「加大雙人床房－附陽台」：3 晚 NT$3,520，1/29 前免費取消、1/27 前不用付款。這個方案不含早餐。",
      dist="到 Alona 海灘開車約 3 公里・嘟嘟車約 5 分鐘",
      rates=[("Booking", "8.9", "108"), ("Agoda", "8.9", "125"), ("Google", "4.8", "34")],
      prices=[("Booking", 1173), ("ZenHotels", 1023), ("Trip.com", 1029), ("Agoda", 1098), ("Klook", 1229), ("官網", 1291)],
      extra="Booking 每晚只貴約 NT$150，但可以免費取消、晚點付款，所以建議在 Booking 訂。Booking 的分項：舒適 9.4、清潔 9.4、員工 9.5、地點 8.0。",
      links=[("Booking 訂房", bk("shas-resort", PG)), ("Google 比價", gg("Shas Resort Panglao")), ("地圖", mp("Shas Resort Panglao"))]),
]
P1 = [
 dict(name="Alona Royal Palm", tag="走路到 Alona", ok=True, why="小飯店、乾淨安靜，含早餐，早起跑行程會幫你準備外帶早餐。過年只比平常貴約一成。大床房（高級特大雙人床房）3 晚 NT$11,852，12/18 只剩 1 間。館內按摩池是公共的。",
      dist="離 Alona 海灘 700 公尺・走路約 12 分鐘", note="含早餐",
      rates=[("Booking", "9.0", "399"), ("Agoda", "9.1", "526"), ("Google", "4.5", "224")],
      prices=[("Booking", 3687), ("Agoda", 4039), ("Vio.com", 4055), ("trivago", 4055)],
      links=[("Booking 訂房", bk("alona-royal-palm-resort-panglao-city1", PG)), ("Google 比價", gg("Alona Royal Palm Resort Panglao")), ("地圖", mp("Alona Royal Palm Resort Panglao"))]),
]
P2 = [
 dict(name="Izla Soanna", tag="最省", ok=True, why="分數高又非常便宜，有行李寄放和機場接送。是經濟雙人房、房間小，訂前請確認是不是獨立衛浴。",
      dist="離 Alona 海灘 1.8 公里・搭嘟嘟車",
      rates=[("Booking", "9.2", "236"), ("Google", "4.8", "93")],
      prices=[("Booking", 391), ("Agoda", 493), ("Tripadvisor", 495)],
      links=[("Booking 訂房", bks("Izla Soanna Panglao", PG)), ("Google 比價", gg("Izla Soanna Panglao")), ("地圖", mp("Izla Soanna Panglao"))]),
 dict(name="Mmint Resort", why="離機場 2 公里，2/8 去機場最近。1/29 前可免費取消、1/27 前不用付款，可以先訂起來保底。",
      dist="離 Alona 海灘 1.9 公里・搭嘟嘟車",
      rates=[("Booking", "9.3", "254"), ("Google", "4.8", "74")],
      prices=[("Booking", 2269), ("Agoda", 2769), ("Tripadvisor", 2780)],
      links=[("Booking 訂房", bk("mmint-resort", PG)), ("地圖", mp("Mmint Resort Panglao"))]),
 dict(name="Selectum Mangrove Resort", why="紅樹林旁很安靜，晚上看得到螢火蟲。飯店官網最便宜。",
      dist="離 Alona 海灘 2.3 公里・搭嘟嘟車",
      rates=[("Booking", "9.1", "264"), ("Google", "4.7", "181"), ("Trip.com", "9.0", "18")],
      prices=[("官網", 2267), ("Klook", 2667), ("Trip.com", 2711), ("Agoda", 2730), ("易遊網", 2731), ("Tripadvisor", 2733), ("Booking", 2870)],
      links=[("Google 比價（找官網）", gg("Selectum Mangrove Resort Danao Panglao")), ("Booking", bk("selectum-mangrove-residence", PG)), ("地圖", mp("Selectum Mangrove Resort Panglao"))]),
 dict(name="Bohol Sojourn Villa Alona", why="一房公寓 33㎡、有溫水泳池。只在 Booking 查到價格。",
      dist="離 Alona 海灘 1.3 公里・走路約 17 分鐘或搭車",
      rates=[("Booking", "9.0", "112")],
      prices=[("Booking", 2481)],
      links=[("Booking 訂房", bk("bohol-sojourn-resort-alona", PG)), ("地圖", mp("Bohol Sojourn Villa Alona Panglao"))]),
]
P3 = [
 dict(name="La Bonito Villa Upscale Jungle Garden", tag="9.8 分", ok=True, why="只收成人的獨棟別墅 80㎡、有廚房，地點評 9.4 分，評價非常高。",
      dist="離 Alona 海灘 3.3 公里・搭車",
      rates=[("Booking", "9.8", "145")],
      prices=[("Booking", 3335)],
      links=[("Booking 訂房", bks("La Bonito Villa Upscale Jungle Garden", PG)), ("地圖", mp("La Bonito Villa Upscale Jungle Garden Panglao"))]),
]
P_OTHERS = [("Villa del OZ", "9.5（147 則）・離 Alona 4.3 公里", "每晚 1,487"),
            ("GREENSPACE（只收成人）", "9.0（208 則）・2.8 公里", "每晚 572"),
            ("Casa D'Hiyas", "9.0（143 則）・3.3 公里", "每晚 638"),
            ("Pitaya Native Guest House", "9.2（115 則）・4.4 公里", "每晚 574"),
            ("Commander Suites（含早）", "9.0（159 則）・5.5 公里", "每晚 1,801"),
            ("Mario Dive Resort（含早）", "9.2（114 則）・6.1 公里", "每晚 2,638"),
            ("HIGALA（只收成人、含早）", "9.1（279 則）・7.2 公里", "每晚 1,145"),
            ("Zinc Fitness Retreat", "9.6（123 則）・8.5 公里", "每晚 1,313")]
P_AB = [
 dict(name="Sophia 的房子 1", why="泳池旁、有門禁社區，排名前 5%。開車 3 分鐘到 Alona，兩房六床，兩人住偏大。", dist="離 Alona 開車 3 分鐘",
      rates=[("Airbnb", "4.96", "449")], prices=[("Airbnb", 1908)], links=[("Airbnb", ab("16118452", PG))]),
 dict(name="Alona Vikings Lodge #5", why="獨棟小屋、特大床。入住付 ₱1,500 押金，房東回訊息偏慢。", dist="走路 10 分鐘到海灘",
      rates=[("Airbnb", "4.88", "102")], prices=[("Airbnb", 1443)], links=[("Airbnb", ab("38746589", PG))]),
 dict(name="Bonsai 按摩浴缸套房（3 JR／4 JR／2 XL）", why="同一棟的三間，陽台有私人按摩浴缸，1/6 前免費取消。缺點：在機場航線下方，每天 4～6 班飛機飛過；對面酒吧卡拉 OK 唱到晚上 10 點左右，房東會給耳塞。要住選 2 XL，在後側比較安靜。", dist="離 Alona 約 2 公里",
      rates=[("Airbnb 3 JR", "4.86", "182"), ("4 JR", "4.84", "166"), ("2 XL", "4.81", "152")], prices=[("3 JR／4 JR", 1444), ("2 XL", 1547)],
      links=[("3 JR", ab("757786450468668351", PG)), ("4 JR", ab("769845776278013939", PG)), ("2 XL", ab("685426162615152348", PG))]),
]
M1 = [
 dict(name="Airbnb：泳池＋健身房單間（Legazpi 公園旁）", tag="已訂", ok=True, why="排名前 5%，走路到 Greenbelt，價格只要 Diamond 的一半，過年沒加價。退房時間中午 12 點、2/3 前免費取消。房源在 Mosaic Tower，可寄放行李；跟房東確認 2/10 寄放到 19:00。", dist="走路到 Greenbelt",
      rates=[("Airbnb", "4.96", "147")], prices=[("Airbnb", 2152)], links=[("Airbnb", ab("1169479717716397353", MK))]),
 dict(name="Makati Diamond Residences", tag="飯店首選", ok=True, why="五個平台分數都很高，地點 9.6 分，走路到 Greenbelt 商場。41㎡、有浴缸和簡易廚房。",
      dist="Legazpi Village・走路到 Greenbelt",
      rates=[("Booking", "9.2", "1,473"), ("Agoda", "9.2", "12,688"), ("Trip.com", "9.3", "428"), ("Hotels.com", "9.4", "1,014"), ("Google", "4.7", "約 4,500")],
      prices=[("Trip.com", 4189), ("易遊網", 4198), ("Klook", 4200), ("官網", 4451), ("Hotels.com", 4826), ("Booking", 4896), ("Agoda", 4896)],
      links=[("Trip.com（搜飯店名）", TRIP_MK), ("Google 比價", gg("Makati Diamond Residences")), ("Agoda", ag("makati-diamond-residences", "manila-ph", MK)), ("Booking", bk("makati-diamond-residences", MK)), ("地圖", mp("Makati Diamond Residences"))]),
 dict(name="Somerset Central Salcedo", tag="省錢", ok=True, why="服務式公寓，在安靜的 Salcedo 區，清潔 9.4～9.5 分。Booking 最便宜的是不可退款方案；2/7 前可免費取消的方案每晚約 NT$4,114。",
      dist="Salcedo Village",
      rates=[("Booking", "9.0", "1,012"), ("Agoda", "9.1", "3,523"), ("Hotels.com", "9.4", "287"), ("Google", "4.7", "732")],
      prices=[("Booking", 3497), ("Agoda", 3870), ("Hotels.com", 4057), ("Trip.com", 4544)],
      links=[("Booking 訂房", bk("somerset-central-salcedo-makati", MK)), ("Agoda", ag("somerset-salcedo-makati-2-bed-executive", "manila-ph", MK)), ("地圖", mp("Somerset Central Salcedo Makati"))]),
]
M_AB = [
 dict(name="Emerald Luxe（Salcedo）", why="Salcedo 區，評價數多。", dist="Salcedo Village",
      rates=[("Airbnb", "4.97", "285")], prices=[("Airbnb", 2062)], links=[("Airbnb", ab("24564410", MK))]),
 dict(name="陽光充足的 Greenbelt 單間", why="Greenbelt 旁。", dist="Greenbelt",
      rates=[("Airbnb", "4.95", "210")], prices=[("Airbnb", 2118)], links=[("Airbnb", ab("15163554", MK))]),
 dict(name="高評分 Greenbelt 房源（陽台＋泳池）", why="可寄放行李，退房時間上午 11 點，2/3 前免費取消。", dist="走路到 Greenbelt",
      rates=[("Airbnb", "4.89", "262")], prices=[("Airbnb", 2005)], links=[("Airbnb", ab("823576119091161724", MK))]),
 dict(name="Air Residences（Ayala 大道）", why="最便宜，離 Greenbelt 稍遠。", dist="Ayala Ave 延伸段",
      rates=[("Airbnb", "4.95", "151")], prices=[("Airbnb", 983)], links=[("Airbnb", ab("1282727194793649340", MK))]),
 dict(name="Gramercy 67 樓景觀公寓", why="高樓景觀，在 Century City，離 Poblacion 餐廳酒吧區近。", dist="Century City",
      rates=[("Airbnb", "4.98", "290")], prices=[("Airbnb", 1920)], links=[("Airbnb", ab("27220874", MK))]),
]

H = []
H.append('<h2 id="stay">住宿 <small>WHERE TO SLEEP</small></h2>')
H.append('<p class="rule">篩選標準：Booking 8.8 分以上、Airbnb 4.5 分以上，評論都要 100 則以上，每晚不超過 NT$5,000；房間有私人按摩浴缸加分（公共的不算）。'
         '全部查過的平台：Booking、Agoda、Trip.com、Hotels.com、Airbnb 都逐頁看完；再用 Google 飯店逐家比價，同時比到 Klook、易遊網、Expedia、Vio.com、Tripadvisor、trivago、Kiwi.com、Traveloka 和飯店官網。'
         '價格是 2026/12/17～18 查到的「每晚含稅」價格，會變動。</p>')
H.append('<h3 class="sub3">邦勞島 2/5、2/6、2/7（3 晚住同一間）</h3>')
H.append('<p class="why small">薄荷島本島（Tagbilaran、Baclayon、Loboc、巧克力山、Anda 等）也查過，符合標準的有 20 間，但到機場和 2/6 跳島出發點要多 15 分鐘到 2 小時，沒有一間比 Shas 划算，所以沒列。</p>')
H.append('<p class="grp">性價比最高</p>')
H += [card(h, pick=True) for h in P0]
H.append('<p class="grp">走路就到 Alona 海灘</p>')
H += [card(h) for h in P1]
H.append('<p class="grp">搭嘟嘟車 5～10 分鐘（1.3～2.3 公里）</p>')
H += [card(h) for h in P2]
H.append('<details><summary>離 Alona 較遠但評分很高（3 公里以上）</summary><div class="inner">' + "\n".join(card(h) for h in P3) +
         '<p class="lbl">其他 9 分以上、評論 100 則以上（都要搭車，Booking 價格）</p>' + mini(P_OTHERS) +
         '<p class="why small">沒列入：每晚超過 NT$5,000 的 Henann Resort Alona Beach、Henann Premier Coast（房間有私人按摩浴缸，每晚約 NT$11,000）、Amorita、Bathala、The Bellevue、Modala、Bohol Beach Club、Tana Mysterious Garden；Henann Tawala（Booking 8.7 分）、Alona Austria／Pyramid Beach／Amarela（已滿房）、Peaceland Hostel（共用衛浴）、Luxu／Halamanan（評論不到 100 則）。</p></div></details>')
H.append('<details><summary>Airbnb（4.8 分以上、評論 100 則以上）</summary><div class="inner">' + "\n".join(card(h) for h in P_AB) + "</div></details>")
H.append('<h3 class="sub3">馬卡蒂 2/8、2/9（2 晚住同一間，2/10 退房後先寄放行李）</h3>')
H += [card(h, pick=(i == 0)) for i, h in enumerate(M1)]
H.append('<details><summary>Airbnb（4.8 分以上、評論 100 則以上、在馬卡蒂）</summary><div class="inner">' + "\n".join(card(h) for h in M_AB) + "</div></details>")
H.append('<details><summary>Traveloka、KKday 怎麼辦</summary><div class="inner"><p class="why">Traveloka 網站擋自動查詢，我只能透過 Google 比到它的價格。想自己確認可以用 Traveloka App 搜上面的飯店名。KKday 的訂房沒有查。</p></div></details>')
stay = "\n".join(H) + "\n\n"

p = "index.html"; s = open(p, encoding="utf-8").read()
a = s.index('<h2 id="stay">'); b = s.index('<h2 id="tours">')
s = s[:a] + stay + s[b:]
css = """.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0;padding:0;list-style:none}
.chips li{font-size:13px;line-height:1.35;padding:4px 8px;border:1px solid var(--line);border-radius:8px;background:var(--bg)}
.chips li b{font-family:var(--mono);font-variant-numeric:tabular-nums}
.chips li.low{border:2px solid var(--sun);background:var(--sun-soft);padding:3px 7px}
.chips li.low em{font-style:normal;font-weight:700;color:var(--sun);margin-left:4px}
.chips.meta li{background:var(--sea-soft);border-color:transparent;color:var(--sea);font-weight:600}
.lbl{font-size:12px;font-weight:700;letter-spacing:.04em;color:var(--muted);margin:12px 0 0}
.why.small{font-size:13px}
.grp{font:700 14px/1.4 var(--sans);color:var(--sea);margin:18px 0 4px;letter-spacing:.06em}
h3.sub3{margin-top:24px}
"""
if ".chips{" not in s:
    s = s.replace("details{background", css + "details{background", 1)
open(p, "w", encoding="utf-8").write(s)
print("住宿區已更新：", len(stay), "字元")
