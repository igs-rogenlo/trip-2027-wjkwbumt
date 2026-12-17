# 產生住宿區 HTML，取代 index.html 中 <h2 id="stay"> 到 <h2 id="tours"> 之間的內容
# 資料：2026/12/17 實查（Booking／Agoda／Trip.com／Hotels.com 全清單＋Google 飯店逐家比價）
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

P1 = [
 dict(name="Alona Royal Palm", tag="首選", why="小飯店、乾淨安靜，含早餐，早起跑行程會幫你準備外帶早餐，很配 2/6、2/7 的行程。過年只比平常貴約一成。夫妻建議選「高級特大雙人床房」（1 張特大床，3 晚 NT$11,816）。",
      dist="離 Alona 海灘 700 公尺・走路約 12 分鐘", note="含早餐",
      rates=[("Booking", "9.1", "398"), ("Agoda", "9.1", "526"), ("Google", "4.5", "224")],
      prices=[("Booking", 3606), ("Agoda", 4039), ("Vio.com", 4055), ("trivago", 4055)],
      links=[("Booking 訂房", bk("alona-royal-palm-resort-panglao-city1", PG)), ("Google 比價", gg("Alona Royal Palm Resort Panglao")), ("地圖", mp("Alona Royal Palm Resort Panglao"))]),
 dict(name="Henann Resort Alona Beach", tag="海灘第一排", ok=True, why="就在 Alona 海灘上，跳島船在飯店後門集合。評論數最多、各平台分數一致。WiFi 評分偏低。",
      dist="離 Alona 海灘 40 公尺",
      rates=[("Booking", "9.2", "586"), ("Agoda", "9.0", "30,809"), ("Trip.com", "9.2", "654"), ("Hotels.com", "9.0", "1,029"), ("Google", "4.5", "約 7,500")],
      prices=[("Klook", 9131), ("Vio.com", 9857), ("Agoda", 9981), ("易遊網", 9989), ("Trip.com", 9995), ("Tripadvisor", 9996), ("Booking", 10080), ("Expedia", 10756), ("Hotels.com", 11114)],
      links=[("Google 比價（找 Klook）", gg("Henann Resort Alona Beach")), ("Agoda", ag("henann-resort-alona-beach", "bohol-ph", PG)), ("Booking", bk("henann-beach-alona-beach", PG)), ("地圖", mp("Henann Resort Alona Beach"))]),
 dict(name="Henann Premier Coast", why="2024 年新開，清潔 9.6 分，頂樓泳池，離機場 2 公里。Agoda 另有每晚 NT$8,572 起的未稅價。",
      dist="離 Alona 海灘 400 公尺", note="含早餐",
      rates=[("Booking", "9.3", "536"), ("Agoda", "9.0", "10,283"), ("Trip.com", "9.4", "558"), ("Hotels.com", "9.4", "319")],
      prices=[("Booking", 10925), ("Trip.com", 11145), ("Hotels.com", 12046)],
      links=[("Booking 訂房", bk("henann-premier-coast-resort", PG)), ("Agoda", ag("henann-premier-coast-resort", "bohol-ph", PG)), ("地圖", mp("Henann Premier Coast Resort Panglao"))]),
 dict(name="Amorita", tag="Booking、Hotels.com 已滿", why="在 Alona 海灘一端的高處，無邊際泳池看得到整片海灘，比較安靜。Agoda 最便宜而且還有房。",
      dist="離 Alona 海灘約 160 公尺",
      rates=[("Booking", "9.0", "359"), ("Agoda", "9.0", "6,169"), ("Hotels.com", "9.2", "473"), ("Trip.com", "9.1", "219"), ("Google", "4.6", "約 1,600")],
      prices=[("Agoda", 10333), ("Tripadvisor", 10594), ("Vio.com", 11812), ("Kiwi.com", 12129), ("Trip.com", 19280), ("易遊網", 19280)],
      links=[("Agoda 訂房", ag("amorita-resort", "bohol-ph", PG)), ("Google 比價", gg("Amorita Resort Bohol")), ("地圖", mp("Amorita Resort Bohol"))]),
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
 dict(name="The Bellevue", tag="Booking 已滿", why="Doljo 海灘的五星度假村，有自己的海灘。白天都在外面的話不太划算。",
      dist="在 Doljo 海灘（不在 Alona）",
      rates=[("Booking", "9.2", "1,113"), ("Agoda", "9.0", "6,594"), ("Hotels.com", "9.2", "769"), ("Trip.com", "9.1", "160"), ("Google", "4.6", "約 3,400")],
      prices=[("Vio.com", 7692), ("官網", 7727), ("Klook", 7767), ("Agoda", 8142), ("易遊網", 8297), ("Trip.com", 8299), ("Tripadvisor", 8299), ("Hotels.com", 10286)],
      links=[("Google 比價", gg("The Bellevue Resort Bohol")), ("Agoda", ag("the-bellevue-resort", "bohol-ph", PG))]),
 dict(name="Modala Beach Resort", tag="Booking、Agoda 已滿", why="Doljo 海灘的五星度假村，私人海灘乾淨。Traveloka 最便宜（網站擋自動查詢，價格是透過 Google 比到的）。",
      dist="在 Doljo 海灘（不在 Alona）",
      rates=[("Booking", "9.1", "729"), ("Agoda", "9.0", "8,119"), ("Trip.com", "9.1", "257"), ("Hotels.com", "9.4", "108"), ("Google", "4.6", "約 1,600")],
      prices=[("Traveloka", 9397), ("Trip.com", 9571), ("易遊網", 9571), ("Tripadvisor", 9571)],
      links=[("Google 比價（找 Traveloka）", gg("Modala Beach Resort Panglao")), ("Trip.com", TRIP_PG)]),
 dict(name="Bohol Beach Club", tag="Booking 已滿", why="Dumaluan 海灘的老牌五星度假村。",
      dist="在 Dumaluan 海灘（不在 Alona）",
      rates=[("Booking", "9.2", "920"), ("Trip.com", "9.0", "243"), ("Google", "4.6", "約 2,400")],
      prices=[("Klook", 11348), ("Trip.com", 11577), ("易遊網", 11577), ("Tripadvisor", 11577), ("trivago", 11577)],
      links=[("Google 比價（找 Klook）", gg("Bohol Beach Club")), ("Trip.com", TRIP_PG)]),
]
P_OTHERS = [("Tana Mysterious Garden", "9.4（336 則）・離 Alona 3.5 公里", "每晚 5,672"),
            ("Villa del OZ", "9.5（147 則）・4.3 公里", "每晚 1,487"),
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
 dict(name="Bonsai 按摩浴缸套房（3 JR／4 JR／2 XL）", why="同一棟的三間，陽台有私人按摩浴缸、可免費取消；靠馬路，有評價提到噪音。", dist="離 Alona 1.5 公里",
      rates=[("Airbnb 3 JR", "4.86", "182"), ("4 JR", "4.84", "166"), ("2 XL", "4.81", "152")], prices=[("3 JR／4 JR", 1444), ("2 XL", 1547)],
      links=[("3 JR", ab("757786450468668351", PG)), ("4 JR", ab("769845776278013939", PG)), ("2 XL", ab("685426162615152348", PG))]),
]
M1 = [
 dict(name="Airbnb：泳池＋健身房單間（Legazpi 公園旁）", tag="首選", why="排名前 5%，走路到 Greenbelt，價格只要 Diamond 的一半，過年沒加價。退房時間中午 12 點、2/3 前免費取消。訂前先問房東 2/10 能不能寄放行李到傍晚，不行就改訂 Diamond。", dist="走路到 Greenbelt",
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
 dict(name="Discovery Primea", why="在 Ayala 大道，清潔、舒適都 9.6 分。Trip.com 最便宜；Booking 的方案入住前一天都能免費取消。",
      dist="Ayala Avenue",
      rates=[("Booking", "9.2", "1,566"), ("Agoda", "9.2", "4,632"), ("Hotels.com", "9.6", "948"), ("Google", "4.6", "約 2,400")],
      prices=[("Trip.com", 3986), ("Vio.com", 5538), ("官網", 5578), ("Agoda", 5623), ("Expedia", 5896), ("Booking", 6041), ("Hotels.com", 6050)],
      links=[("Trip.com（搜飯店名）", TRIP_MK), ("Booking", bk("discovery-primea", MK)), ("Agoda", ag("discovery-primea-hotel", "manila-ph", MK))]),
 dict(name="Makati Shangri-La", why="就在 Ayala Center 旁邊的五星飯店。Agoda 最便宜。", dist="Ayala Center",
      rates=[("Booking", "9.0", "1,285"), ("Hotels.com", "9.4", "1,001"), ("Google", "4.6", "約 7,400")],
      prices=[("Agoda", 6617), ("Hotels.com", 7765), ("Booking", 8065), ("Vio.com", 8631)],
      links=[("Google 比價", gg("Makati Shangri-La Manila")), ("Booking", bk("makati-shangri-la-manila", MK))]),
]
M_OTHERS = [("The Peninsula Manila", "Booking 9.0（1,036 則）・Hotels.com 9.4", "每晚 8,723（Agoda）"),
            ("Fairmont Makati", "Booking 9.0（315 則）・Hotels.com 9.4", "每晚 12,441"),
            ("Raffles Makati", "Booking 9.4（103 則）", "每晚 14,563")]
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
H.append('<p class="rule">篩選標準：Booking 9.0 分以上、Airbnb 4.8 分以上，評論都要 100 則以上；其他平台分數也要一致（例如 Bathala 在 Booking 9.1 分，但 Agoda、Trip.com 只有 8.8，所以不列）。'
         '全部查過的平台：Booking、Agoda、Trip.com、Hotels.com、Airbnb 都逐頁看完；再用 Google 飯店逐家比價，同時比到 Klook、易遊網、Expedia、Vio.com、Tripadvisor、trivago、Kiwi.com、Traveloka 和飯店官網。'
         '價格是 2026/12/17 查到的「每晚含稅」價格，會變動。</p>')
H.append('<h3 class="sub3">邦勞島 2/5、2/6、2/7（3 晚住同一間）</h3>')
H.append('<p class="grp">走路就到 Alona 海灘</p>')
H += [card(h, pick=(i == 0)) for i, h in enumerate(P1)]
H.append('<p class="grp">搭嘟嘟車 5～10 分鐘（1.3～2.3 公里）</p>')
H += [card(h) for h in P2]
H.append('<details><summary>離 Alona 較遠但評分很高（3 公里以上）</summary><div class="inner">' + "\n".join(card(h) for h in P3) +
         '<p class="lbl">其他 9 分以上、評論 100 則以上（都要搭車，Booking 價格）</p>' + mini(P_OTHERS) +
         '<p class="why small">沒列入：Bathala（其他平台 8.8 分）、Henann Tawala（Booking 8.7 分）、Alona Austria／Pyramid Beach／Amarela（已滿房）、Peaceland Hostel（共用衛浴）、Luxu／Halamanan（評論不到 100 則）。</p></div></details>')
H.append('<details><summary>Airbnb（4.8 分以上、評論 100 則以上）</summary><div class="inner">' + "\n".join(card(h) for h in P_AB) + "</div></details>")
H.append('<h3 class="sub3">馬卡蒂 2/8、2/9（2 晚住同一間，2/10 退房後先寄放行李）</h3>')
H += [card(h, pick=(i == 0)) for i, h in enumerate(M1)]
H.append('<details><summary>更高價的五星（9 分以上）</summary><div class="inner">' + mini(M_OTHERS) +
         '<p class="why small">沒列入：City Garden Grand、Seda Residences（Booking 8.8 分）、New World（8.6）、Holiday Inn & Suites（8.9）、Aruga（8.7）。</p></div></details>')
H.append('<details><summary>Airbnb（4.8 分以上、評論 100 則以上、在馬卡蒂）</summary><div class="inner">' + "\n".join(card(h) for h in M_AB) + "</div></details>")
H.append('<details><summary>Traveloka、KKday 怎麼辦</summary><div class="inner"><p class="why">Traveloka 網站擋自動查詢，我只能透過 Google 比到它的價格（例如 Modala）。想自己確認可以用 Traveloka App 搜上面的飯店名。KKday 的訂房沒有查。</p></div></details>')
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
