#!/usr/bin/env python3
"""Build public/index.html from data/flights.csv.

Usage:  pip install airportsdata  &&  (cd build && npm install)  &&  python3 build/build.py [YYYYMMDD]
The optional date is the cut-off between flown and planned flights (default: today).
"""
import csv, collections, datetime, html, json, math, os, subprocess, sys

import airportsdata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, 'build')
TODAY = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime('%Y%m%d')

A = airportsdata.load('IATA')
# Closed airports missing from airportsdata
A['SXF'] = {'lat': 52.380, 'lon': 13.522, 'country': 'DE', 'city': 'Berlin', 'name': 'Schönefeld'}
A['RYG'] = {'lat': 59.379, 'lon': 10.786, 'country': 'NO', 'city': 'Rygge', 'name': 'Moss Rygge'}

COUNTRY = {'AE': 'United Arab Emirates', 'AT': 'Austria', 'AU': 'Australia', 'AZ': 'Azerbaijan', 'BA': 'Bosnia and Herzegovina',
    'BE': 'Belgium', 'CA': 'Canada', 'CH': 'Switzerland', 'CN': 'China', 'CZ': 'Czechia', 'DE': 'Germany', 'DK': 'Denmark',
    'EC': 'Ecuador', 'ES': 'Spain', 'FR': 'France', 'GB': 'United Kingdom', 'GR': 'Greece', 'HK': 'Hong Kong', 'HR': 'Croatia',
    'HU': 'Hungary', 'ID': 'Indonesia', 'IE': 'Ireland', 'IL': 'Israel', 'IN': 'India', 'IS': 'Iceland', 'IT': 'Italy',
    'JP': 'Japan', 'KR': 'South Korea', 'KW': 'Kuwait', 'MV': 'Maldives', 'MY': 'Malaysia', 'NL': 'Netherlands', 'NO': 'Norway',
    'OM': 'Oman', 'PH': 'Philippines', 'PL': 'Poland', 'PT': 'Portugal', 'QA': 'Qatar', 'RO': 'Romania', 'SE': 'Sweden',
    'SG': 'Singapore', 'SK': 'Slovakia', 'TH': 'Thailand', 'TR': 'Türkiye', 'TW': 'Taiwan', 'US': 'United States', 'VN': 'Vietnam'}
CITY = {'BSL': 'Basel / Mulhouse', 'CFU': 'Corfu', 'CHQ': 'Chania', 'CRK': 'Clark', 'DAD': 'Da Nang', 'HAN': 'Hanoi',
    'SGN': 'Ho Chi Minh City', 'IST': 'Istanbul', 'KHH': 'Kaohsiung', 'KWL': 'Guilin', 'KRK': 'Kraków', 'LPA': 'Gran Canaria',
    'TFS': 'Tenerife', 'FUE': 'Fuerteventura', 'ACE': 'Lanzarote', 'FLR': 'Florence', 'SVQ': 'Seville', 'FRA': 'Frankfurt',
    'HHN': 'Hahn', 'GNI': 'Green Island', 'TTT': 'Taitung', 'PPS': 'Puerto Princesa', 'XIY': "Xi'an", 'YYZ': 'Toronto',
    'PMI': 'Palma de Mallorca', 'TOD': 'Tioman Island', 'UTP': 'U-Tapao', 'DUS': 'Düsseldorf', 'ZRH': 'Zürich',
    'TSR': 'Timișoara', 'URC': 'Ürümqi', 'KEF': 'Reykjavík', 'CRL': 'Charleroi'}
AIRPORT_NAME = {'ISL': 'Atatürk', 'IST': 'Istanbul Airport', 'SAW': 'Sabiha Gökçen', 'SXF': 'Schönefeld', 'TXL': 'Tegel',
    'BER': 'Brandenburg', 'NAY': 'Nanyuan', 'PEK': 'Capital', 'PKX': 'Daxing', 'SHA': 'Hongqiao', 'PVG': 'Pudong',
    'HND': 'Haneda', 'NRT': 'Narita', 'BKK': 'Suvarnabhumi', 'DMK': 'Don Mueang', 'CGK': 'Soekarno-Hatta',
    'HLP': 'Halim Perdanakusuma', 'LHR': 'Heathrow', 'LGW': 'Gatwick', 'LTN': 'Luton', 'STN': 'Stansted', 'LCY': 'City',
    'ORY': 'Orly', 'TSA': 'Songshan'}
AIRLINE = {'KL': 'KLM', 'EZY': 'easyJet', 'EK': 'Emirates', 'QR': 'Qatar Airways', 'FR': 'Ryanair', 'HV': 'Transavia',
    'TK': 'Turkish', 'VY': 'Vueling', 'LH': 'Lufthansa', 'CI': 'China Airlines', 'AF': 'Air France', 'BA': 'British Airways',
    'NE': 'SkyEurope', 'MH': 'Malaysia Airlines', 'TG': 'Thai Airways', 'CA': 'Air China', 'CZ': 'China Southern',
    'MU': 'China Eastern', 'W6': 'Wizz Air', 'FD': 'Thai AirAsia', 'DL': 'Delta', 'LX': 'Swiss', 'KU': 'Kuwait Airways',
    'TH': 'THAI', 'TG': 'Thai Airways', 'VZ': 'Thai Vietjet', 'PG': 'Bangkok Airways', 'SK': 'SAS', 'LS': 'Jet2', 'BD': 'bmi', 'XG': 'Clickair', '5J': 'Cebu Pacific'}
FAMILY = {'737': 'Boeing 737', '747': 'Boeing 747', '757': 'Boeing 757', '767': 'Boeing 767', '777': 'Boeing 777',
    '787': 'Boeing 787', '330': 'Airbus A330', '340': 'Airbus A340', '350': 'Airbus A350', '380': 'Airbus A380',
    'A350': 'Airbus A350'}
SPECIAL_TYPE = {'146-RJ85': 'Avro RJ85', '146-RJ100': 'Avro RJ100', 'F70': 'Fokker 70', 'DH8-400': 'Dash 8-400',
    'DH7-100': 'Dash 7', 'D28-200': 'Dornier 228', 'A72-500': 'ATR 72-500', 'A42-500': 'ATR 42-500',
    '737-MAX-8': 'Boeing 737 MAX 8', 'A350': 'Airbus A350',
    '350': 'Airbus A350', '32S': 'Airbus A320 family', 'A72': 'ATR 72'}


def city(c): return CITY.get(c, A[c]['city'])
def esc(s): return html.escape(s or '')
def fmt(n): return f'{n:,}'
def ymd(d): return f'{d[:4]}-{d[4:6]}-{d[6:]}'
def nice_date(d): return datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])).strftime('%-d %b %Y')


def type_name(t):
    if t in SPECIAL_TYPE: return SPECIAL_TYPE[t]
    p = t.split('-')[0]
    if p in FAMILY: return FAMILY[p] + t[len(p):]
    if t.startswith('A') and t[1:4].isdigit(): return 'Airbus ' + t
    if t.startswith('E1'): return 'Embraer ' + t
    if t.startswith('CRJ'): return 'Bombardier ' + t
    return t


def family(t):
    p = t.split('-')[0]
    if p in FAMILY: return FAMILY[p]
    if t[:3] in ('A31', 'A32') or t == '32S': return 'A320 family'
    return type_name(t)


def airline(fn):
    if fn[:3] in ('EZY', 'EZS', 'EJU'): return 'easyJet'
    return AIRLINE.get(fn[:2], fn[:2])


def km(a, b):
    p1, l1, p2, l2 = map(math.radians, [A[a]['lat'], A[a]['lon'], A[b]['lat'], A[b]['lon']])
    return 2 * 6371 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2))


rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'flights.csv'), encoding='utf-8')))
rows.sort(key=lambda f: (f['date'], (f['time'] or '').zfill(4)))
missing = {c for f in rows for c in (f['dept'], f['arr']) if c not in A}
if missing: sys.exit(f'Unknown airport codes: {missing}. Add them to A in build.py.')
past = [f for f in rows if f['date'] <= TODAY]
planned = [f for f in rows if f['date'] > TODAY]
for f in past: f['km'] = km(f['dept'], f['arr'])

# ---------- stats ----------
N = len(past)
total_km = round(sum(f['km'] for f in past))
dep = collections.Counter(f['dept'] for f in past)
arr = collections.Counter(f['arr'] for f in past)
visits = dep + arr
codes = sorted(visits)
countries = {A[c]['country'] for c in codes}
types = {f['aircraft'] for f in past}
regs = collections.Counter(f['registration'] for f in past if f['registration'])
hours = sum(f['km'] / 800 + 0.5 for f in past)
years = collections.Counter(f['date'][:4] for f in past)
year_list = [(str(y), years.get(str(y), 0)) for y in range(int(past[0]['date'][:4]), int(past[-1]['date'][:4]) + 1)]
peak_year, peak_n = max(year_list, key=lambda x: (x[1], x[0]))
routes = collections.Counter(tuple(sorted((f['dept'], f['arr']))) for f in past)
top_route, top_route_n = routes.most_common(1)[0]
longest = max(past, key=lambda f: f['km'])
shortest = min(past, key=lambda f: f['km'])
airlines = collections.Counter(airline(f['flight']) for f in past)
families = collections.Counter(family(f['aircraft']) for f in past)
single_types = sorted({type_name(t) for t, n in collections.Counter(f['aircraft'] for f in past).items() if n == 1})
alone = sum(f['alone yes*/no'].strip() == '*' for f in past)
redeye = sum(1 for f in past if f['time'].isdigit() and int(f['time']) < 500)
cls = collections.Counter(f['class'] for f in past)
first_class = [f for f in past if f['class'] == 'F']
top_reg, top_reg_n = regs.most_common(1)[0]
top_reg_flights = [f for f in past if f['registration'] == top_reg]
home, home_n = visits.most_common(1)[0]

# ---------- map ----------
mapdata = {
    'routes': [[A[a]['lon'], A[a]['lat'], A[b]['lon'], A[b]['lat'], n] for (a, b), n in routes.items()],
    'airports': [[A[c]['lon'], A[c]['lat'], c, visits[c]] for c in codes],
    'labels': [[c, 8, dy] for c, dy in [('AMS', -10), ('DOH', -8), ('DXB', 6), ('BKK', 4), ('PEK', -6), ('TPE', 4),
                                         ('JFK', 4), ('UIO', 4), ('KUL', 4)]],
}
map_svg = subprocess.run(['node', os.path.join(BUILD, 'map.mjs')], input=json.dumps(mapdata), capture_output=True,
                         text=True, check=True).stdout


# ---------- html pieces ----------
def bars(items):
    mx = max(v for _, v in items)
    return ''.join(f'<div class="bar"><span class="k">{esc(k)}</span><span class="t"><i style="width:{v / mx * 100:.1f}%"></i>'
                   f'</span><span class="v">{v}</span></div>' for k, v in items)


def years_svg():
    W, H, pl, pb, pt = 520, 200, 26, 22, 14
    mx = max(50, math.ceil(peak_n / 25) * 25)
    bw = (W - pl) / len(year_list)
    s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Flights per year">'
    for t in range(0, mx + 1, 25):
        y = pt + (H - pb - pt) * (1 - t / mx)
        s += (f'<line x1="{pl}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)"/>'
              f'<text x="{pl - 6}" y="{y + 4:.1f}" text-anchor="end" fill="var(--mute)" font-family="IBM Plex Mono,monospace" font-size="10">{t}</text>')
    for i, (yr, n) in enumerate(year_list):
        h = (H - pb - pt) * n / mx; x = pl + i * bw + 1.5; peak = yr == peak_year; cx = x + (bw - 3) / 2
        s += (f'<rect x="{x:.1f}" y="{H - pb - h:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" fill="var({"--amber" if peak else "--sky"})" '
              f'opacity="{1 if peak else .75}"><title>{yr}: {n}</title></rect>')
        if peak: s += f'<text x="{cx:.1f}" y="{H - pb - h - 5:.1f}" text-anchor="middle" fill="var(--amber)" font-family="IBM Plex Mono,monospace" font-size="10">{n}</text>'
        if int(yr) % 5 == 0: s += f'<text x="{cx:.1f}" y="{H - 6}" text-anchor="middle" fill="var(--mute)" font-family="IBM Plex Mono,monospace" font-size="10">{yr}</text>'
    return s + '</svg>'


def strip(f, label):
    extra = f' · {esc(city(f["dept"]))} to {esc(city(f["arr"]))}' if f['km'] < 300 else ''
    seat = f' · seat {esc(f["seat"])}' if f['seat'] else ''
    return (f'<div class="strip"><span class="code">{f["dept"]}</span><span class="mid"><b>{fmt(round(f["km"]))} km</b>'
            f'{esc(f["flight"])} · {esc(type_name(f["aircraft"]))}</span><span class="code">{f["arr"]}</span>'
            f'<span class="tag">{label}{extra} · {nice_date(f["date"])}{seat}</span></div>')


def flight_rows():
    out = []
    for f in rows:
        pl = f['date'] > TODAY
        ap = lambda c: f'<abbr title="{esc(city(c))}">{c}</abbr>'
        t = f['time']; tm = '—' if not t else t.zfill(4)[:2] + ':' + t.zfill(4)[2:]
        out.append(f'<tr{" class=\"planned\"" if pl else ""}><td data-s="{f["date"]}{(t or "").zfill(4)}">{ymd(f["date"])}</td>'
                   f'<td>{tm}</td><td>{esc(f["flight"])}{" <span class=\"pl\">planned</span>" if pl else ""}</td>'
                   f'<td>{ap(f["dept"])}</td><td>{ap(f["arr"])}</td><td>{esc(f["registration"]) or "—"}</td>'
                   f'<td>{esc(type_name(f["aircraft"]))}</td><td>{esc(f["seat"]) or "—"}</td></tr>')
    return ''.join(out)


def airport_rows():
    first = {}
    for f in past:
        for c in (f['dept'], f['arr']): first.setdefault(c, f['date'])
    bycity = collections.Counter(city(c) for c in codes)
    out = []
    for c in sorted(codes, key=lambda c: (first[c], c)):
        nm = AIRPORT_NAME.get(c, A[c]['name']) if bycity[city(c)] > 1 else ''
        place = esc(city(c)) + (f' <span class="apn">({esc(nm)})</span>' if nm else '')
        cc = A[c]['country']
        out.append(f'<tr><td><b>{c}</b></td><td>{place}</td><td><abbr title="{esc(COUNTRY.get(cc, cc))}">{cc}</abbr></td>'
                   f'<td data-s="{first[c]}">{ymd(first[c])}</td><td class="num">{dep[c]}</td><td class="num">{arr[c]}</td>'
                   f'<td class="num">{visits[c]}</td></tr>')
    return ''.join(out)


up_front = cls['C'] + cls['F'] + cls.get('P', 0)
fc_txt = ''
if first_class:
    f = first_class[0]; fc_txt = f' ({esc(f["flight"])} {f["dept"]}–{f["arr"]}, {f["date"][:4]})'
reg_years = sorted({f['date'][:4] for f in top_reg_flights})
reg_years_txt = ', '.join(reg_years[:-1]) + ' and ' + reg_years[-1] if len(reg_years) > 1 else reg_years[0]
reg_type = type_name(top_reg_flights[0]['aircraft'])
y2021 = years.get('2021', 0)
first_month = datetime.date(int(past[0]['date'][:4]), int(past[0]['date'][4:6]), 1).strftime('%b %Y')
last_month = datetime.date(int(past[-1]['date'][:4]), int(past[-1]['date'][4:6]), 1).strftime('%b %Y')
home_share = 'more than half of the total' if home_n * 2 > N else f'{home_n / N:.0%} of the total'

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Janco's Logbook</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@500;700;900&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
{open(os.path.join(BUILD, 'style.css'), encoding='utf-8').read()}</style>
</head>
<body style="margin:0">
<div class="wrap">
  <header class="hero">
    <div>
      <div class="eyebrow">Janco's flight log · {first_month} – {last_month}</div>
      <h1>{fmt(total_km)} km<small>flown across {N} flights</small></h1>
    </div>
    <div class="equiv">
      <div><b>{total_km / 40075:.1f}×</b>around the Earth</div>
      <div><b>{total_km / 384400:.1f}×</b>to the Moon</div>
    </div>
  </header>

  <div class="map" aria-label="Map of every route flown">{map_svg}<span class="cap">Every route flown · amber = flown 5 times or more</span></div>

  <div class="board">
    <div class="tile"><span class="n">{N}</span><span class="l">Flights</span></div>
    <div class="tile"><span class="n">{len(codes)}</span><span class="l">Airports</span></div>
    <div class="tile"><span class="n">{len(countries)}</span><span class="l">Countries</span></div>
    <div class="tile"><span class="n">{len(types)}</span><span class="l">Aircraft types</span></div>
    <div class="tile"><span class="n">{len(regs)}</span><span class="l">Different aircraft</span></div>
    <div class="tile"><span class="n">~{round(hours / 24)}</span><span class="l">Days in the air*</span></div>
  </div>

  <div class="grid">
    <section class="years">
      <h2>Flights <span>per year</span></h2>
      <div>{years_svg()}</div>
      <p class="note">{peak_year} was the busiest year, with {peak_n} flights. Covid brought it down to {y2021} in 2021.</p>
    </section>

    <section>
      <h2>Home <span>base</span></h2>
      <div class="bars">{bars([(f"{c} {city(c)}", n) for c, n in visits.most_common(7)])}</div>
      <p class="note">{esc(city(home))} features in {home_n} flights, {home_share}. The most-flown route is {top_route[0]} ⇄ {top_route[1]} ({top_route_n} times).</p>
    </section>

    <section>
      <h2>The <span>extremes</span></h2>
      {strip(longest, 'Longest')}
      {strip(shortest, 'Shortest')}
    </section>

    <section>
      <h2>Favourite <span>airlines</span></h2>
      <div class="bars">{bars(airlines.most_common(8))}</div>
    </section>

    <section>
      <h2>Aircraft <span>families</span></h2>
      <div class="bars">{bars(families.most_common(8))}</div>
      <p class="note">{families.most_common(1)[0][0]} is the most flown family. {len(single_types)} types were flown only once, including {", ".join(single_types[:3])}.</p>
    </section>

    <section>
      <h2>Good <span>to know</span></h2>
      <div class="facts">
        <div class="fact"><b>{alone}</b><p>flights travelled alone ({alone / N:.0%})</p></div>
        <div class="fact"><b>{redeye}</b><p>red-eyes departing between midnight and 5 am</p></div>
        <div class="fact"><b>{up_front}</b><p>flights up front: {cls['C']} in business, {cls['F']} in first{fc_txt}</p></div>
        <div class="fact"><b>{top_reg_n}×</b><p>on the same {esc(reg_type)}, {esc(top_reg)}, in {reg_years_txt}</p></div>
      </div>
    </section>
  </div>

  <section class="full" id="all-flights">
    <h2>All <span>flights</span></h2>
    <div class="tools"><label for="q">Filter</label><input id="q" type="search" placeholder="Type a year, airport, flight number, registration or type" autocomplete="off"><span id="qn" class="count">{len(rows)} flights</span></div>
    <div class="tbl tall"><table id="tf"><thead><tr><th data-k="s">Date</th><th>STD</th><th>Flight</th><th>From</th><th>To</th><th>Registration</th><th>Aircraft</th><th>Seat</th></tr></thead><tbody>{flight_rows()}</tbody></table></div>
    <p class="note">STD is the scheduled local departure time. Hover over an airport code to see its city.{f" The last {len(planned)} rows are planned trips." if planned else ""} Click a column heading to sort.</p>
  </section>

  <section class="full" id="all-airports">
    <h2>All <span>airports</span></h2>
    <div class="tbl"><table id="ta"><thead><tr><th>Code</th><th>City</th><th>Country</th><th aria-sort="ascending">First visit</th><th class="num" data-k="n">Departed</th><th class="num" data-k="n">Arrived</th><th class="num" data-k="n">Total</th></tr></thead><tbody>{airport_rows()}</tbody></table></div>
    <p class="note">{len(codes)} airports, flown flights only. Sorted by first visit. The airport name is added in brackets where you used more than one airport in the same city. Click a column heading to sort.</p>
  </section>

  <footer>Distances are great-circle distances between airports. *Time in the air is an estimate (distance ÷ 800 km/h + 30 min per flight). Planned trips after {nice_date(TODAY)} are not included in the statistics.</footer>
</div>
{open(os.path.join(BUILD, 'tables.js'), encoding='utf-8').read()}
</body>
</html>
'''
out = os.path.join(ROOT, 'public', 'index.html')
open(out, 'w', encoding='utf-8').write(page)
print(f'Built {out}: {N} flown + {len(planned)} planned flights, {fmt(total_km)} km, {len(codes)} airports, {len(countries)} countries')
