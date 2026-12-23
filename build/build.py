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
    'HHN': 'Frankfurt', 'GNI': 'Green Island', 'TTT': 'Taitung', 'PPS': 'Puerto Princesa', 'XIY': "Xi'an", 'YYZ': 'Toronto',
    'PMI': 'Palma de Mallorca', 'TOD': 'Tioman Island', 'UTP': 'U-Tapao', 'DUS': 'Düsseldorf', 'ZRH': 'Zürich',
    'TSR': 'Timișoara', 'SZB': 'Kuala Lumpur', 'URC': 'Ürümqi', 'KEF': 'Reykjavík', 'CRL': 'Brussels', 'BGY': 'Milan', 'EWR': 'New York', 'RYG': 'Oslo'}
AIRPORT_NAME = {'CRL': 'Charleroi', 'BRU': 'Zaventem', 'BGY': 'Bergamo', 'MXP': 'Malpensa', 'EWR': 'Newark', 'JFK': 'JFK', 'RYG': 'Rygge', 'OSL': 'Gardermoen', 'KUL': 'KLIA', 'SZB': 'Subang', 'FRA': 'International', 'HHN': 'Hahn', 'ISL': 'Atatürk', 'IST': 'Istanbul Airport', 'SAW': 'Sabiha Gökçen', 'SXF': 'Schönefeld', 'TXL': 'Tegel',
    'BER': 'Brandenburg', 'NAY': 'Nanyuan', 'PEK': 'Capital', 'PKX': 'Daxing', 'SHA': 'Hongqiao', 'PVG': 'Pudong',
    'HND': 'Haneda', 'NRT': 'Narita', 'BKK': 'Suvarnabhumi', 'DMK': 'Don Mueang', 'CGK': 'Soekarno-Hatta',
    'HLP': 'Halim Perdanakusuma', 'LHR': 'Heathrow', 'LGW': 'Gatwick', 'LTN': 'Luton', 'STN': 'Stansted', 'LCY': 'City',
    'ORY': 'Orly', 'TSA': 'Songshan'}
AIRLINE = {'5J': 'Cebu Pacific', 'AB': 'Air Berlin', 'AF': 'Air France', 'AI': 'Air India', 'AK': 'AirAsia',
    'BA': 'British Airways', 'BD': 'bmi', 'BE': 'Flybe', 'BR': 'EVA Air', 'CA': 'Air China', 'CI': 'China Airlines',
    'CX': 'Cathay Pacific', 'CZ': 'China Southern', 'D7': 'AirAsia X', 'DA': 'Daily Air', 'DD': 'Nok Air', 'DL': 'Delta',
    'DY': 'Norwegian', 'EK': 'Emirates', 'EN': 'Air Dolomiti', 'EQ': 'TAME', 'EW': 'Eurowings', 'EY': 'Etihad',
    'FD': 'Thai AirAsia', 'FM': 'Shanghai Airlines', 'FR': 'Ryanair', 'FY': 'Firefly', 'GA': 'Garuda Indonesia',
    'HV': 'Transavia', 'IB': 'Iberia', 'ID': 'Batik Air', 'IG': 'Meridiana', 'J8': 'Berjaya Air', 'JD': 'Capital Airlines',
    'KE': 'Korean Air', 'KL': 'KLM', 'KN': 'China United', 'KU': 'Kuwait Airways', 'LH': 'Lufthansa', 'LS': 'Jet2',
    'LX': 'Swiss', 'MF': 'Xiamen Airlines', 'MH': 'Malaysia Airlines', 'MM': 'Peach', 'MP': 'Martinair', 'MU': 'China Eastern',
    'NB': 'Sterling', 'NE': 'SkyEurope', 'OQ': 'Chongqing Airlines', 'OR': 'TUI fly', 'PG': 'Bangkok Airways', 'QG': 'Citilink',
    'QR': 'Qatar Airways', 'SK': 'SAS', 'SN': 'Brussels Airlines', 'TG': 'Thai Airways', 'TK': 'Turkish Airlines',
    'TP': 'TAP Air Portugal', 'VJ': 'VietJet Air', 'VN': 'Vietnam Airlines', 'VY': 'Vueling', 'VZ': 'Thai Vietjet',
    'W6': 'Wizz Air', 'WE': 'Thai Smile', 'WW': 'WOW air', 'WX': 'CityJet', 'XG': 'Clickair', 'Z2': 'Philippines AirAsia',
    'EZY': 'easyJet'}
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
def nice_date(d): return f"{int(d[6:])} {datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])).strftime('%b %Y')}"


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
    if t.startswith('E1'): return 'Embraer E-Jet'
    if t.startswith('CRJ'): return 'Bombardier CRJ'
    if t.startswith('146'): return 'BAe 146 / Avro RJ'
    if t.startswith(('A42', 'A72')): return 'ATR 42/72'
    if t.startswith(('DH8', 'DH7')): return 'De Havilland Dash 7/8'
    return type_name(t)


# Brands flown under several airline codes are merged into one airline
BRAND = {'EZY': 'easyJet', 'EZS': 'easyJet', 'EJU': 'easyJet',
         'AK': 'AirAsia', 'FD': 'AirAsia', 'D7': 'AirAsia', 'Z2': 'AirAsia',
         'VJ': 'Vietjet', 'VZ': 'Vietjet'}
def maker(t):
    fam = family(t)
    for key, name in (('Boeing', 'Boeing'), ('Airbus', 'Airbus'), ('A320', 'Airbus'), ('Embraer', 'Embraer'),
                      ('Bombardier', 'Bombardier'), ('BAe', 'BAe Systems (Avro)'), ('ATR', 'ATR'),
                      ('De Havilland', 'De Havilland Canada'), ('Fokker', 'Fokker'), ('Dornier', 'Dornier')):
        if fam.startswith(key): return name
    return fam


def airline_code(fn): return fn[:3] if fn[:3] in ('EZY', 'EZS', 'EJU') else fn[:2]
# Airlines no longer flying passengers get a dagger after their name
DEFUNCT = {'bmi', 'Martinair', 'SkyEurope', 'Clickair', 'Sterling', 'Meridiana', 'WOW air', 'Air Berlin', 'Flybe', 'TAME', 'Thai Smile'}
def airline(fn):
    c = airline_code(fn)
    name = BRAND.get(c) or AIRLINE.get(c, c)
    return name + '†' if name in DEFUNCT else name
def name_html(n):
    return (esc(n[:-1]) + '<abbr class="dag" title="No longer flying">†</abbr>') if n.endswith('†') else esc(n)


def km(a, b):
    p1, l1, p2, l2 = map(math.radians, [A[a]['lat'], A[a]['lon'], A[b]['lat'], A[b]['lon']])
    return 2 * 6371 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2))


rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'flights.csv'), encoding='utf-8')))
rows.sort(key=lambda f: (f['date'], (f['time'] or '').zfill(4)))
missing = {c for f in rows for c in (f['dept'], f['arr']) if c not in A}
if missing: sys.exit(f'Unknown airport codes: {missing}. Add them to A in build.py.')
for f in rows:
    f['km'] = km(f['dept'], f['arr'])
    f['pl'] = f['date'] > TODAY
planned = [f for f in rows if f['pl']]
flown = [f for f in rows if not f['pl']]
past = rows  # all statistics include planned flights; planned contributions are highlighted
P = len(planned)
planned_km = round(sum(f['km'] for f in planned))
def npl(fl): return sum(1 for f in fl if f['pl'])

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
# Unique airframes: type family + MSN where known, otherwise the registration
n_airframes = len({(family(f['aircraft']), f['msn'].strip('()†')) if f.get('msn') else ('reg', f['registration'])
                   for f in past if f['registration']})
hours = sum(f['km'] / 800 + 0.5 for f in past)
years = collections.Counter(f['date'][:4] for f in past)
year_list = [(str(y), years.get(str(y), 0)) for y in range(int(past[0]['date'][:4]), int(past[-1]['date'][:4]) + 1)]
peak_year, peak_n = max(year_list, key=lambda x: (x[1], x[0]))
year_km = collections.defaultdict(float); year_km_pl = collections.defaultdict(float)
for f in rows:
    year_km[f['date'][:4]] += f['km']
    if f['pl']: year_km_pl[f['date'][:4]] += f['km']
peak_km_year = max(year_km, key=lambda y: year_km[y]); peak_km = year_km[peak_km_year]
routes = collections.Counter(tuple(sorted((f['dept'], f['arr']))) for f in past)
top_route, top_route_n = routes.most_common(1)[0]
longest = max(past, key=lambda f: f['km'])
shortest = min(past, key=lambda f: f['km'])
airlines = collections.Counter(airline(f['flight']) for f in past)
families = collections.Counter(family(f['aircraft']) for f in past)
single_types = sorted({type_name(t) for t, n in collections.Counter(f['aircraft'] for f in past).items() if n == 1})
alone = sum(f['alone yes*/no'].strip() == '*' for f in past)
is_redeye = lambda f: f['time'].isdigit() and int(f['time']) < 500
redeye = sum(1 for f in past if is_redeye(f)); redeye_p = sum(1 for f in planned if is_redeye(f))
cls = collections.Counter(f['class'] for f in past)
first_class = [f for f in past if f['class'] == 'F']
top_reg, top_reg_n = regs.most_common(1)[0]
top_reg_flights = [f for f in past if f['registration'] == top_reg]
home, home_n = visits.most_common(1)[0]
_bycity = collections.Counter(city(c) for c in codes)
def place(c):
    # City name; adds the airport name when more than one airport in that city appears in the log
    return f'{city(c)} ({AIRPORT_NAME.get(c, A[c]["name"])})' if _bycity[city(c)] > 1 else city(c)
fl_codes = {c for f in flown for c in (f['dept'], f['arr'])}
new_codes = len(set(codes) - fl_codes)
new_cc = len(countries - {A[c]['country'] for c in fl_codes})
new_types = len(types - {f['aircraft'] for f in flown})


# ---------- map ----------
def rid(a, b): return '-'.join(sorted((a, b)))


mapdata = {
    'routes': [[A[a]['lon'], A[a]['lat'], A[b]['lon'], A[b]['lat'], n, rid(a, b),
                all(f['pl'] for f in rows if rid(f['dept'], f['arr']) == rid(a, b))] for (a, b), n in routes.items()],
    'airports': [[A[c]['lon'], A[c]['lat'], c, visits[c]] for c in codes],
    # Label every airport on a route flown 6 times or more (offsets are worked out in map.mjs)
    'labels': sorted({c for (a, b), n in routes.items() if n >= 6 for c in (a, b)}, key=lambda c: -visits[c]),
}
def render_map(data):
    return json.loads(subprocess.run(['node', os.path.join(BUILD, 'map.mjs')], input=json.dumps(data), capture_output=True,
                                     encoding='utf-8', check=True).stdout)


MAP = render_map(mapdata)

STYLE = open(os.path.join(BUILD, 'style.css'), encoding='utf-8').read()
SCRIPT = open(os.path.join(BUILD, 'site.js'), encoding='utf-8').read()
PAGES = [('index', 'Summary'), ('flights', 'Flights'), ('airports', 'Airports'), ('routes', 'Routes'),
         ('airlines', 'Airlines'), ('aircraft', 'Aircraft'), ('airframes', 'Airframes')]


def href(p): return './' if p == 'index' else f'{p}.html'


def layout(page, title, body):
    links = ''.join(f'<a href="{href(p)}"{" aria-current=\"page\"" if p == page else ""}>{label}</a>' for p, label in PAGES)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@500;700;900&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
{STYLE}</style>
</head>
<body style="margin:0">
<nav class="nav" aria-label="Pages"><div class="navin"><a class="brand" href="./">Janco's <span>Flight Log</span></a><div class="links">{links}</div></div></nav>
<div class="wrap">
{body}
  <footer>Distances are great-circle distances between airports. Statistics include {plural(P, 'planned flight')} after {nice_date(TODAY)}; <span class="pcol">purple</span> marks numbers that include them.</footer>
</div>
{SCRIPT}
</body>
</html>
'''


# ---------- shared html helpers ----------
def pill(p, short=False):
    if not p: return ''
    return f'<span class="pp" title="includes {plural(p, "planned flight")}">{p if short else plural(p, "planned", "planned")}</span>'


def title_p(p): return f' title="includes {plural(p, "planned flight")}"' if p else ''


def bars(items):
    # items: [(label, total, planned)]; bars split flown / planned
    mx = max(n for _, n, _ in items)
    return ''.join(f'<div class="bar"><span class="k">{esc(k)}</span><span class="t"><i style="width:{(n - p) / mx * 100:.1f}%"></i>'
                   f'<i class="plan" style="width:{p / mx * 100:.1f}%"></i></span>'
                   f'<span class="v{" hasp" if p else ""}"{title_p(p)}>{n}</span></div>' for k, n, p in items)


def tiles(items, four=True):
    out = []
    for n, l, s, link in items:
        tag = f'a href="{href(link)}"' if link else 'div'
        end = 'a' if link else 'div'
        sub = f'<span class="s">{s}</span>' if s else ''
        if isinstance(n, tuple): n = f'{n[0]}' + (f'<span class="np" title="includes planned flights">◷</span>' if n[1] else '')
        out.append(f'<{tag} class="tile"><span class="n">{n}</span><span class="l">{l}</span>{sub}</{end}>')
    return f'<div class="board{" four" if four else ""}">{"".join(out)}</div>'


def pagehead(eyebrow, title, intro):
    legend = (f' <span class="pcol">Purple</span> marks numbers that include your {plural(P, "planned flight")}.' if P else '')
    return f'<header class="pagehead"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{intro}{legend}</p></header>'


# Airports no longer open to passenger flights
CLOSED = {'ISL': 'closed to passenger flights in April 2019 (replaced by IST)',
          'NAY': 'closed in September 2019 (replaced by Beijing Daxing)',
          'SXF': 'became BER Terminal 5 in October 2020, closed in February 2021',
          'TXL': 'closed in November 2020 (replaced by BER)',
          'RYG': 'closed to civil flights in November 2016 (still a military airbase)'}
def dag(c): return f'<abbr class="dag" title="{esc(CLOSED[c][0].upper() + CLOSED[c][1:])}">†</abbr>' if c in CLOSED else ''
def ap(c):
    t = f'{place(c)}, {COUNTRY.get(A[c]["country"], A[c]["country"])}' + (f' · {CLOSED[c]}' if c in CLOSED else '')
    return f'<abbr title="{esc(t)}">{c}</abbr>{dag(c)}'
def dcell(d): return f'<td data-s="{d}"{" class=\"fd\" title=\"planned\"" if d > TODAY else ""}>{ymd(d)}</td>'
def ncell(v, txt=None): return f'<td class="num" data-s="{v}">{txt if txt is not None else fmt(v)}</td>'
def ccell(fl): p = npl(fl); return f'<td class="num" data-s="{len(fl)}">{pill(p, True)}{len(fl)}</td>'
def rcls(fl, extra=''):
    p = npl(fl); c = ' '.join(x for x in (extra, 'fut' if p == len(fl) else ('part' if p else '')) if x)
    return f' class="{c}"' if c else ''
def tip(items, limit=3):
    items = list(items)
    shown = ', '.join(esc(x) for x in items[:limit])
    if len(items) <= limit: return shown
    return f'<abbr title="{esc(", ".join(items))}">{shown} +{len(items) - limit}</abbr>'


def expander(items, what, stack=False):
    # Count button that reveals the list of items
    sep = '' if stack else ' '
    body = sep.join(f'<span>{esc(x)}</span>' if stack else x for x in items)
    return (f'<div class="aplist"><button type="button" class="cnt" aria-expanded="false" title="Show the {what}">{len(items)}</button>'
            f'<span class="codes{" stack" if stack else ""}" hidden>{body}</span></div>')


def msn_html(m):
    # (12345) = likely, not confirmed; 12345† = confirmed scrapped, stored or withdrawn from use
    gone = m.endswith('†'); m = m.rstrip('†')
    out = f'<abbr title="Likely, not confirmed by the sources">{esc(m)}</abbr>' if m.startswith('(') else esc(m)
    return out + ('<abbr class="dag" title="Scrapped, stored or withdrawn from use (confirmed)">†</abbr>' if gone else '')


def table(tid, heads, body_rows, unit, filter_hint, extra_tools='', tall=False):
    th = ''.join(f'<th{" class=\"num\" data-k=\"n\"" if k == "n" else (" data-k=\"n\"" if k == "nl" else "")}{" aria-sort=\"" + s + "\"" if s else ""}>{h}</th>'
                 for h, k, s in heads)
    return (f'<section class="full"><div class="tools"><label for="q-{tid}">Filter</label>'
            f'<input id="q-{tid}" data-filter="{tid}" type="search" placeholder="{filter_hint}" autocomplete="off">{extra_tools}'
            f'<span class="count" data-count-for="{tid}" data-unit="{unit}">{len(body_rows)} {unit}</span></div>'
            f'<div class="tbl{" tall" if tall else " list"}"><table id="{tid}" class="sortable"><thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(body_rows)}</tbody></table></div></section>')


def years_svg():
    # Mirrored chart: flights per year above the axis, kilometres per year below it
    W, pl = 520, 44
    top, up, band, down = 16, 118, 18, 112          # label room, flights area, year band, km area
    axis = top + up; base = axis + band; H = base + down + 14
    mx = max(50, math.ceil(peak_n / 25) * 25)
    km_step = 50000
    kmx = max(km_step, math.ceil(peak_km / km_step) * km_step)
    bw = (W - pl) / len(year_list)
    mono = 'font-family="IBM Plex Mono,monospace" font-size="10"'
    s = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Flights and kilometres per year"><defs><pattern id="hatch" width="5" height="5" '
         f'patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="var(--bg)"/>'
         f'<line x1="0" y1="0" x2="0" y2="5" stroke="var(--plan)" stroke-width="2"/></pattern></defs>')
    for t in range(25, mx + 1, 25):
        y = axis - up * t / mx
        s += (f'<line x1="{pl}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)" stroke-dasharray="2 3"/>'
              f'<text x="{pl - 6}" y="{y + 4:.1f}" text-anchor="end" fill="var(--mute)" {mono}>{t}</text>')
    for t in range(km_step, kmx + 1, km_step):
        y = base + down * t / kmx
        s += (f'<line x1="{pl}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)" stroke-dasharray="2 3"/>'
              f'<text x="{pl - 6}" y="{y + 4:.1f}" text-anchor="end" fill="var(--mute)" {mono}>{t // 1000}k</text>')
    s += (f'<line x1="{pl}" x2="{W}" y1="{axis}" y2="{axis}" stroke="var(--line)"/><line x1="{pl}" x2="{W}" y1="{base}" y2="{base}" stroke="var(--line)"/>'
          f'<text x="{pl - 6}" y="{axis - 2}" text-anchor="end" fill="var(--sky)" {mono}>▲ fl</text>'
          f'<text x="{pl - 6}" y="{base + 11}" text-anchor="end" fill="var(--amber-dim)" {mono}>▼ km</text>')
    pyears = collections.Counter(f['date'][:4] for f in planned)
    for i, (yr, n) in enumerate(year_list):
        x = pl + i * bw + 1.5; w = bw - 3; cx = x + w / 2
        # flights (up)
        h = up * n / mx; p = pyears.get(yr, 0); hp = up * p / mx; hf = h - hp; peak = yr == peak_year
        s += (f'<rect x="{x:.1f}" y="{axis - hf:.1f}" width="{w:.1f}" height="{hf:.1f}" fill="var(--sky)" opacity="{1 if peak else .7}">'
              f'<title>{yr}: {n} flights</title></rect>')
        if p: s += (f'<rect x="{x + .5:.1f}" y="{axis - h + .5:.1f}" width="{w - 1:.1f}" height="{max(hp - 1, 0):.1f}" fill="url(#hatch)" '
                    f'stroke="var(--plan)" stroke-width="1"><title>{yr}: {n} flights ({p} planned)</title></rect>')
        if peak: s += f'<text x="{cx:.1f}" y="{axis - h - 4:.1f}" text-anchor="middle" fill="var(--sky)" {mono}>{n}</text>'
        # kilometres (down)
        k = year_km.get(yr, 0); kp = year_km_pl.get(yr, 0)
        hk = down * k / kmx; hkp = down * kp / kmx; hkf = hk - hkp; kpeak = yr == peak_km_year
        s += (f'<rect x="{x:.1f}" y="{base:.1f}" width="{w:.1f}" height="{hkf:.1f}" fill="var({"--amber" if kpeak else "--amber-dim"})">'
              f'<title>{yr}: {fmt(round(k))} km</title></rect>')
        if kp: s += (f'<rect x="{x + .5:.1f}" y="{base + hkf + .5:.1f}" width="{w - 1:.1f}" height="{max(hkp - 1, 0):.1f}" fill="url(#hatch)" '
                     f'stroke="var(--plan)" stroke-width="1"><title>{yr}: {fmt(round(k))} km ({fmt(round(kp))} km planned)</title></rect>')
        if kpeak: s += f'<text x="{cx:.1f}" y="{base + hk + 11:.1f}" text-anchor="middle" fill="var(--amber)" {mono}>{round(k / 1000)}k</text>'
        if int(yr) % 5 == 0: s += f'<text x="{cx:.1f}" y="{axis + 13}" text-anchor="middle" fill="var(--mute)" {mono}>{yr}</text>'
    return s + '</svg>'


def strip(f, label):
    extra = f' · {esc(place(f["dept"]))} to {esc(place(f["arr"]))}' if f['km'] < 300 else ''
    seat = f' · seat {esc(f["seat"])}' if f['seat'] else ''
    return (f'<div class="strip"><span class="code">{f["dept"]}</span><span class="mid"><b>{fmt(round(f["km"]))} km</b>'
            f'{esc(f["flight"])} · {esc(type_name(f["aircraft"]))}</span><span class="code">{f["arr"]}</span>'
            f'<span class="tag">{label}{extra} · {nice_date(f["date"])}{seat}{" <span class=\"pp\">planned</span>" if f["pl"] else ""}</span></div>')


def plural(n, one, many=None): return f'{n} {one if n == 1 else (many or one + "s")}'


# ---------- summary (front page) ----------
up_front = cls['C'] + cls['F']
fc_txt = ''
if first_class:
    f = first_class[0]; fc_txt = f' ({esc(f["flight"])} {f["dept"]}–{f["arr"]}, {f["date"][:4]})'
reg_years = sorted({f['date'][:4] for f in top_reg_flights})
reg_years_txt = ', '.join(reg_years[:-1]) + ' and ' + reg_years[-1] if len(reg_years) > 1 else reg_years[0]
reg_type = type_name(top_reg_flights[0]['aircraft'])
first_month = datetime.date(int(past[0]['date'][:4]), int(past[0]['date'][4:6]), 1).strftime('%b %Y')
last_month = datetime.date(int(past[-1]['date'][:4]), int(past[-1]['date'][4:6]), 1).strftime('%b %Y')
home_share = 'more than half of the total' if home_n * 2 > N else f'{home_n / N:.0%} of the total'

PV = collections.Counter([f['dept'] for f in planned] + [f['arr'] for f in planned])
PA = collections.Counter(airline(f['flight']) for f in planned)
PF = collections.Counter(family(f['aircraft']) for f in planned)
last_flown_month = datetime.date(int(flown[-1]['date'][:4]), int(flown[-1]['date'][4:6]), 1).strftime('%b %Y')
summary = f'''
  <header class="hero">
    <div>
      <div class="eyebrow">Janco's flight log · {first_month} – {last_month}{f' · <span class="pcol">incl. {P} planned</span>' if P else ''}</div>
      <h1>{fmt(total_km)} km<small>across {N} flights</small></h1>{f'<p class="pnote">Includes {fmt(planned_km)} km on {P} planned flights</p>' if P else ''}
    </div>
    <div class="equiv">
      <div><b>{total_km / 40075:.1f}×</b>around the Earth</div>
      <div><b>{total_km / 384400:.1f}×</b>to the Moon</div>
    </div>
  </header>
  <div class="map zmap" aria-label="Map of every route flown">{MAP['svg']}<span class="cap">Every route flown · pinch, Ctrl + scroll or +/− to zoom, drag to pan · amber = flown 6 times or more · dashed purple = planned only</span></div>
  {tiles([((N, P), 'Flights', '', 'flights'), ((len(codes), new_codes), 'Airports', '', 'airports'), ((len(countries), new_cc), 'Countries', '', 'airports'),
          ((len(types), new_types), 'Aircraft types', '', 'aircraft'), (n_airframes, 'Different aircraft', f'{len(regs)} registrations', 'airframes'),
          ((f'~{round(hours / 24)}', P), 'Days in the air*', '', None)], four=False)}
  <div class="grid">
    <section class="years">
      <h2>Flights <span>&amp; km per year</span></h2>
      <div>{years_svg()}</div>
      <p class="note">Flights point up, kilometres point down. {peak_year} was the busiest year, with {peak_n} flights; {peak_km_year} covered the most distance, {fmt(round(peak_km))} km. Covid brought it down to {years.get('2021', 0)} flights in 2021.</p>
    </section>
    <section>
      <h2>Home <span>base</span></h2>
      <div class="bars">{bars([(f"{c} {place(c)}", n, PV[c]) for c, n in visits.most_common(7)])}</div>
      <p class="note">{esc(place(home))} features in {home_n} flights, {home_share}. The most-flown route is {top_route[0]} ⇄ {top_route[1]} ({top_route_n} times).</p>
    </section>
    <section>
      <h2>The <span>extremes</span></h2>
      {strip(longest, 'Longest')}
      {strip(shortest, 'Shortest')}
    </section>
    <section>
      <h2>Favourite <span>airlines</span></h2>
      <div class="bars">{bars([(k, n, PA[k]) for k, n in airlines.most_common(8)])}</div>
    </section>
    <section>
      <h2>Aircraft <span>families</span></h2>
      <div class="bars">{bars([(k, n, PF[k]) for k, n in families.most_common(8)])}</div>
      <p class="note">The {families.most_common(1)[0][0]} is the most flown family. {len(single_types)} types were flown only once, including {", ".join(single_types[:3])}.</p>
    </section>
    <section>
      <h2>Good <span>to know</span></h2>
      <div class="facts">
        <div class="fact"><b>{alone}</b><p>flights travelled alone ({alone / N:.0%})</p></div>
        <div class="fact"><b>{redeye}{pill(redeye_p, True)}</b><p>red-eyes departing between midnight and 5 am</p></div>
        <div class="fact"><b>{up_front}</b><p>flights up front: {cls['C']} in business, {cls['F']} in first{fc_txt}</p></div>
        <div class="fact"><b>{top_reg_n}×</b><p>on the same {esc(reg_type)}, {esc(top_reg)}, in {reg_years_txt}</p></div>
      </div>
    </section>
  </div>
  <p class="note">*Time in the air is an estimate: distance ÷ 800 km/h plus 30 minutes per flight.</p>
'''

# ---------- flights ----------
frows = []
for f in rows:
    pl = f['date'] > TODAY
    t = f['time']; tm = '—' if not t else t.zfill(4)[:2] + ':' + t.zfill(4)[2:]
    if 'x' in tm: tm = f'<abbr title="Approximate time, not verified">{tm}</abbr>'
    frows.append(f'<tr{" class=\"planned\"" if pl else ""}><td data-s="{f["date"]}{(t or "").zfill(4)}">{ymd(f["date"])}</td>'
                 f'<td>{tm}</td><td>{esc(f["flight"])}{" <span class=\"pl\">planned</span>" if pl else ""}</td>'
                 f'<td>{ap(f["dept"])}</td><td>{ap(f["arr"])}</td><td>{esc(f["registration"]) or "—"}</td>'
                 f'<td>{esc(type_name(f["aircraft"]))}</td><td>{esc(f["seat"]) or "—"}</td></tr>')
flights_page = pagehead('All flights', 'Flights', f'Every flight in the log, oldest first: {N} flown and {len(planned)} planned. '
                        'STD is the scheduled local departure time. Hover over an airport code to see its city.') + \
    table('tf', [('Date', 's', 'ascending'), ('STD', '', ''), ('Flight', '', ''), ('From', '', ''), ('To', '', ''),
                 ('Registration', '', ''), ('Aircraft', '', ''), ('Seat', '', '')], frows, 'flights',
          'Type a year, airport, flight number, registration or type')

# ---------- airports ----------
first_visit = {}
for f in past:
    for c in (f['dept'], f['arr']): first_visit.setdefault(c, f['date'])
bycity = collections.Counter(city(c) for c in codes)
arows = []
for c in sorted(codes, key=lambda c: (first_visit[c], c)):
    nm = AIRPORT_NAME.get(c, A[c]['name']) if bycity[city(c)] > 1 else ''
    plc = esc(city(c)) + (f' <span class="apn">({esc(nm)})</span>' if nm else '')
    cc = A[c]['country']
    afl = [f for f in rows if c in (f['dept'], f['arr'])]
    arows.append(f'<tr{rcls(afl)} data-ap="{c}" data-label="{esc(c + " · " + place(c) + ", " + COUNTRY.get(cc, cc) + " · " + str(visits[c]) + " flights")}"><td><b>{c}</b>{dag(c)}</td><td>{plc}</td><td><abbr title="{esc(COUNTRY.get(cc, cc))}">{cc}</abbr></td>'
                 f'{dcell(first_visit[c])}{ncell(dep[c])}{ncell(arr[c])}{ccell(afl)}</tr>')
newest_ap = max(codes, key=lambda c: (first_visit[c], c))
cty = lambda c: A[c]['country']
crow = []
for cc in sorted(countries, key=lambda k: (min(first_visit[c] for c in codes if cty(c) == k), k)):
    aps = sorted((c for c in codes if cty(c) == cc), key=lambda c: first_visit[c])
    legs = [(f, c) for f in rows for c in (f['dept'], f['arr']) if cty(c) == cc]
    d = sum(dep[c] for c in aps); a = sum(arr[c] for c in aps); tot = d + a
    p = sum(1 for f, _ in legs if f['pl'])
    dom = [f for f in rows if cty(f['dept']) == cc and cty(f['arr']) == cc]
    dates = sorted(f['date'] for f, _ in legs)
    cls_ = ' class="fut"' if p == tot else (' class="part"' if p else '')
    nm = esc(COUNTRY.get(cc, cc))
    crow.append(f'<tr{cls_} data-aps="{" ".join(aps)}" data-label="{esc(COUNTRY.get(cc, cc) + " · " + plural(len(aps), "airport") + " · " + str(tot) + " flights")}">'
                f'<td data-s="{nm}"><span class="ccode">{cc}</span><button type="button" class="ctry" title="Show {nm} on the map"><b>{nm}</b></button></td>'
                f'<td data-s="{len(aps)}"><div class="aplist"><button type="button" class="cnt" aria-expanded="false" title="Show the airport codes">{len(aps)}</button>'
                f'<span class="codes" hidden>{" ".join(ap(c) for c in aps)}</span></div></td>'
                f'{ncell(d)}{ncell(a)}<td class="num" data-s="{tot}">{pill(p, True)}{tot}</td>'
                f'{ncell(len(dom), pill(npl(dom), True) + str(len(dom)) if dom else "—")}{dcell(dates[0])}{dcell(dates[-1])}</tr>')
cityrows = []
city_keys = {}
for c in codes: city_keys.setdefault((city(c), cty(c)), []).append(c)
for (cn, cc), aps in sorted(city_keys.items(), key=lambda kv: (min(first_visit[c] for c in kv[1]), kv[0])):
    aps = sorted(aps, key=lambda c: first_visit[c])
    legs = [(f, c) for f in rows for c in (f['dept'], f['arr']) if c in aps]
    d = sum(dep[c] for c in aps); a = sum(arr[c] for c in aps); tot = d + a
    p = sum(1 for f, _ in legs if f['pl'])
    dates = sorted(f['date'] for f, _ in legs)
    cls_ = ' class="fut"' if p == tot else (' class="part"' if p else '')
    cname = esc(cn)
    cityrows.append(f'<tr{cls_} data-aps="{" ".join(aps)}" data-label="{esc(cn + ", " + COUNTRY.get(cc, cc) + " · " + plural(len(aps), "airport") + " · " + str(tot) + " flights")}">'
                    f'<td data-s="{cname}"><span class="ccode"><abbr title="{esc(COUNTRY.get(cc, cc))}">{cc}</abbr></span><button type="button" class="ctry" title="Show {cname} on the map"><b>{cname}</b></button></td>'
                    f'<td data-s="{len(aps)}"><div class="aplist"><button type="button" class="cnt" aria-expanded="false" title="Show the airport codes">{len(aps)}</button>'
                    f'<span class="codes" hidden>{" ".join(ap(c) for c in aps)}</span></div></td>'
                    f'{ncell(d)}{ncell(a)}<td class="num" data-s="{tot}">{pill(p, True)}{tot}</td>'
                    f'{dcell(dates[0])}{dcell(dates[-1])}</tr>')
multi_cities = sum(1 for v in city_keys.values() if len(v) > 1)
MAPA = render_map(dict(mapdata, mode='airports', labels=[],
                       airports=[[A[c]['lon'], A[c]['lat'], c, visits[c], all(f['pl'] for f in rows if c in (f['dept'], f['arr'])),
                                  f'{place(c)}, {COUNTRY.get(A[c]["country"], A[c]["country"])}'] for c in codes]))
airports_page = pagehead('All airports', 'Airports', 'Every airport you have flown from or to, in the order you first visited. '
                         'Switch to cities or countries to group them. '
                         'The airport name is added in brackets where you used more than one airport in the same city. '
                         '† = airport no longer open to passenger flights.') + \
    tiles([(len(codes), 'Airports', f'in {len(city_keys)} cities', None), (len(countries), 'Countries', '', None),
           (home, 'Most visited', f'{esc(place(home))} · {home_n} flights', None),
           (newest_ap, 'Newest', f'{esc(place(newest_ap))} · {ymd(first_visit[newest_ap])}', None)]) + \
    f'''<div class="map amap" aria-label="Map of every airport">{MAPA['svg']}
    <div class="mapbar" hidden><span class="lbl"></span><button type="button" class="reset">Show all</button></div>
    <span class="cap">Click an airport or a table row to zoom in · pinch, Ctrl + scroll or +/− to zoom, drag to pan · red = 15 visits or more · purple = planned only</span></div>
    <script type="application/json" id="appos">{json.dumps(MAPA['pos'])}</script>''' + \
    '<div class="seg" role="group" aria-label="Group airports by"><button type="button" data-view="v-ap" aria-pressed="true">By airport</button>' \
    '<button type="button" data-view="v-city" aria-pressed="false">By city</button>' \
    '<button type="button" data-view="v-cc" aria-pressed="false">By country</button></div>' + \
    '<div id="v-ap" class="view">' + \
    table('ta', [('Code', '', ''), ('City', '', ''), ('Country', '', ''), ('First visit', 's', 'ascending'),
                 ('Departed', 'n', ''), ('Arrived', 'n', ''), ('Total', 'n', '')], arows, 'airports',
          'Type a code, city or country') + '</div>' + \
    '<div id="v-city" class="view" hidden>' + \
    table('tcity', [('City', '', ''), ('Airports', 'nl', ''), ('Departed', 'n', ''), ('Arrived', 'n', ''), ('Total', 'n', ''),
                    ('First visit', 's', 'ascending'), ('Last visit', 's', '')], cityrows, 'cities',
          'Type a city, country or airport code') + '</div>' + \
    '<div id="v-cc" class="view" hidden>' + \
    table('tc', [('Country', '', ''), ('Airports', 'nl', ''), ('Departed', 'n', ''),
                 ('Arrived', 'n', ''), ('Total', 'n', ''), ('Domestic', 'n', ''), ('First visit', 's', 'ascending'),
                 ('Last visit', 's', '')], crow, 'countries', 'Type a country, airport code or city') + '</div>'

# ---------- routes ----------
by_route = collections.defaultdict(list)
for f in past: by_route[rid(f['dept'], f['arr'])].append(f)
rrows = []
for r, fl in sorted(by_route.items(), key=lambda x: (-len(x[1]), x[0])):
    a, b = r.split('-')
    if A[a]['lon'] > A[b]['lon']: a, b = b, a  # west → east reads more naturally
    out = sum(1 for f in fl if f['dept'] == a); back = len(fl) - out
    dist = round(fl[0]['km'])
    al = [k for k, _ in collections.Counter(airline(f['flight']) for f in fl).most_common()]
    ty = [k for k, _ in collections.Counter(type_name(f['aircraft']) for f in fl).most_common()]
    label = f'{a} ⇄ {b} · {place(a)} – {place(b)} · {fmt(dist)} km · {len(fl)}×'
    rrows.append(f'<tr{rcls(fl)} data-route="{r}" data-label="{esc(label)}"><td><b><abbr title="{esc(place(a))} – {esc(place(b))}">{a} ⇄ {b}</abbr></b></td>'
                 f'{ccell(fl)}<td class="num" data-s="{out}">{out} / {back}</td>{ncell(dist)}{ncell(round(sum(f['km'] for f in fl)))}'
                 f'<td data-s="{len(al)}">{expander(al, "airlines", stack=True)}</td><td data-s="{len(ty)}">{expander(ty, "aircraft types", stack=True)}</td>{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
once = sum(1 for fl in by_route.values() if len(fl) == 1)
far_route = max(by_route, key=lambda r: by_route[r][0]['km'])
km_route = max(by_route, key=lambda r: by_route[r][0]['km'] * len(by_route[r]))
routes_page = pagehead('All routes', 'Routes', 'Each airport pair counts as one route, whichever way you flew it. '
                       'Click a route in the table or on the map to zoom to it.') + \
    f'''<div class="map rmap" aria-label="Interactive route map">{MAP['svg']}
    <div class="mapbar" hidden><span class="lbl"></span><button type="button" class="reset">Show all</button></div>
    <span class="cap">Click a route to zoom in · pinch, Ctrl + scroll or +/− to zoom, drag to pan · amber = flown 6 times or more · dashed purple = planned only</span></div>
    <script type="application/json" id="bbox">{json.dumps(MAP['bbox'])}</script>''' + \
    tiles([(len(by_route), 'Routes', f'{once} flown only once', None),
           (f'{top_route_n}×', 'Most flown', f'{top_route[0]} ⇄ {top_route[1]}', None),
           (fmt(round(by_route[far_route][0]['km'])), 'Longest route (km)', far_route.replace('-', ' ⇄ '), None),
           (fmt(round(by_route[km_route][0]['km'] * len(by_route[km_route]))), 'Most km on one route',
            f'{km_route.replace("-", " ⇄ ")} · {len(by_route[km_route])}×', None)]) + \
    table('tr', [('Route', '', ''), ('Flights', 'n', 'descending'), ('Out / back', 'n', ''), ('Distance km', 'n', ''),
                 ('Total km', 'n', ''), ('Airlines', 'nl', ''), ('Aircraft', 'nl', ''), ('First', 's', ''), ('Last', 's', '')],
          rrows, 'routes', 'Type an airport, city, airline or aircraft type')

# ---------- aircraft types ----------
by_type = collections.defaultdict(list)
for f in past: by_type[f['aircraft']].append(f)
trows = []
for t, fl in sorted(by_type.items(), key=lambda x: (-len(x[1]), type_name(x[0]))):
    tkm = round(sum(f['km'] for f in fl))
    al = [k for k, _ in collections.Counter(airline(f['flight']) for f in fl).most_common()]
    nreg = len({f['registration'] for f in fl if f['registration']})
    lf = max(fl, key=lambda f: f['km'])
    trows.append(f'<tr{rcls(fl)}><td><b>{esc(type_name(t))}</b></td><td>{esc(family(t))}</td>{ccell(fl)}{ncell(tkm)}'
                 f'{ncell(round(tkm / len(fl)))}<td data-s="{len(al)}">{expander(al, "airlines", stack=True)}</td>{ncell(nreg)}'
                 f'<td data-s="{round(lf["km"])}">{lf["dept"]}–{lf["arr"]} <span class="muted">{fmt(round(lf["km"]))} km</span></td>'
                 f'{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
type_counts = collections.Counter({t: len(fl) for t, fl in by_type.items()})
top_t, top_t_n = type_counts.most_common(1)[0]
km_t = max(by_type, key=lambda t: sum(f['km'] for f in by_type[t]))
new_t = max(by_type, key=lambda t: by_type[t][0]['date'])
by_fam = collections.defaultdict(list)
for f in past: by_fam[family(f['aircraft'])].append(f)
fam_rows = []
for fam, fl in sorted(by_fam.items(), key=lambda x: (-len(x[1]), x[0])):
    tkm = round(sum(f['km'] for f in fl))
    tys = [k for k, _ in collections.Counter(type_name(f['aircraft']) for f in fl).most_common()]
    al = [k for k, _ in collections.Counter(airline(f['flight']) for f in fl).most_common()]
    nreg = len({f['registration'] for f in fl if f['registration']})
    lf = max(fl, key=lambda f: f['km'])
    fam_rows.append(f'<tr{rcls(fl)}><td><b>{esc(fam)}</b></td><td data-s="{len(tys)}">{expander(tys, "aircraft types", stack=True)}</td>{ccell(fl)}{ncell(tkm)}'
                    f'{ncell(round(tkm / len(fl)))}<td data-s="{len(al)}">{expander(al, "airlines", stack=True)}</td>{ncell(nreg)}'
                    f'<td data-s="{round(lf["km"])}">{lf["dept"]}–{lf["arr"]} <span class="muted">{fmt(round(lf["km"]))} km</span></td>'
                    f'{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
by_mk = collections.defaultdict(list)
for f in past: by_mk[maker(f['aircraft'])].append(f)
mk_rows = []
for mk, fl in sorted(by_mk.items(), key=lambda x: (-len(x[1]), x[0])):
    tkm = round(sum(f['km'] for f in fl))
    fams = [k for k, _ in collections.Counter(family(f['aircraft']) for f in fl).most_common()]
    tys = [k for k, _ in collections.Counter(type_name(f['aircraft']) for f in fl).most_common()]
    al = [k for k, _ in collections.Counter(airline(f['flight']) for f in fl).most_common()]
    nreg = len({f['registration'] for f in fl if f['registration']})
    lf = max(fl, key=lambda f: f['km'])
    mk_rows.append(f'<tr{rcls(fl)}><td><b>{esc(mk)}</b></td><td data-s="{len(fams)}">{expander(fams, "families", stack=True)}</td>'
                   f'<td data-s="{len(tys)}">{expander(tys, "aircraft types", stack=True)}</td>{ccell(fl)}{ncell(tkm)}'
                   f'{ncell(round(tkm / len(fl)))}<td data-s="{len(al)}">{expander(al, "airlines", stack=True)}</td>{ncell(nreg)}'
                   f'<td data-s="{round(lf["km"])}">{lf["dept"]}–{lf["arr"]} <span class="muted">{fmt(round(lf["km"]))} km</span></td>'
                   f'{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
aircraft_page = pagehead('All aircraft', 'Aircraft', 'Every aircraft type you have flown, as written in your log. '
                         'Switch to families to group variants together, such as the A319, A320 and A321, or to manufacturers. '
                         'Longest is the longest single flight on that type or family.') + \
    tiles([(len(by_type), 'Types', f'in {len(by_fam)} families from {len(by_mk)} manufacturers', None),
           (top_t_n, 'Most flown type', esc(type_name(top_t)), None),
           (fmt(round(sum(f['km'] for f in by_type[km_t]))), 'Most km on one type', esc(type_name(km_t)), None),
           (esc(type_name(new_t)).split(' ', 1)[-1], 'Newest type', f'{esc(type_name(new_t))} · {ymd(by_type[new_t][0]["date"])}', None)]) + \
    '<div class="seg" role="group" aria-label="Group aircraft by"><button type="button" data-view="v-type" aria-pressed="true">By type</button>' \
    f'<button type="button" data-view="v-fam" aria-pressed="false">By family</button>' \
    f'<button type="button" data-view="v-mk" aria-pressed="false">By manufacturer</button></div>' + \
    '<div id="v-type" class="view">' + \
    table('tt', [('Type', '', ''), ('Family', '', ''), ('Flights', 'n', 'descending'), ('Total km', 'n', ''), ('Avg km', 'n', ''),
                 ('Airlines', 'nl', ''), ('Registrations', 'n', ''), ('Longest', 'nl', ''), ('First', 's', ''), ('Last', 's', '')],
          trows, 'types', 'Type an aircraft, family or airline') + '</div>' + \
    '<div id="v-fam" class="view" hidden>' + \
    table('tfam', [('Family', '', ''), ('Types', 'nl', ''), ('Flights', 'n', 'descending'), ('Total km', 'n', ''), ('Avg km', 'n', ''),
                   ('Airlines', 'nl', ''), ('Registrations', 'n', ''), ('Longest', 'nl', ''), ('First', 's', ''), ('Last', 's', '')],
          fam_rows, 'families', 'Type a family, aircraft or airline') + '</div>' + \
    '<div id="v-mk" class="view" hidden>' + \
    table('tmk', [('Manufacturer', '', ''), ('Families', 'nl', ''), ('Types', 'nl', ''), ('Flights', 'n', 'descending'),
                  ('Total km', 'n', ''), ('Avg km', 'n', ''), ('Airlines', 'nl', ''), ('Registrations', 'n', ''),
                  ('Longest', 'nl', ''), ('First', 's', ''), ('Last', 's', '')],
          mk_rows, 'manufacturers', 'Type a manufacturer, family, aircraft or airline') + '</div>'

# ---------- registrations ----------
by_reg = collections.defaultdict(list)
for f in past:
    if f['registration']: by_reg[f['registration']].append(f)
# Group flights by airframe: same type family + MSN = same aircraft, whatever registration it carried
def frame_key(f):
    m = (f.get('msn') or '').strip('()†')
    return (family(f['aircraft']), m) if m else ('reg', f['registration'])
by_frame = collections.defaultdict(list)
for f in past:
    if f['registration']: by_frame[frame_key(f)].append(f)
def best_msn(fl):
    ms = [f['msn'] for f in fl if f.get('msn')]
    if not ms: return ''
    core = ms[0].strip('()†')
    sure = any(not m.startswith('(') for m in ms)
    gone = any(m.endswith('†') for m in ms)
    return (core if sure else f'({core})') + ('†' if gone else '')
grows = []
for k, fl in sorted(by_frame.items(), key=lambda x: (x[1][0]['date'], x[1][0]['time'].zfill(4))):
    n = len(fl)
    regs = list(dict.fromkeys(f['registration'] for f in fl))
    ty = [t for t, _ in collections.Counter(type_name(f['aircraft']) for f in fl).most_common()]
    al = [a for a, _ in collections.Counter(airline(f['flight']) for f in fl).most_common()]
    rts = [f'{f["dept"]}–{f["arr"]} ({f["date"][:4]}{", planned" if f["pl"] else ""})' for f in fl]
    m = best_msn(fl)
    chip = f'<span class="chip" title="Flown {n} times on this airframe">{n}×</span>' if n > 1 else ''
    msn_cell = f'<td data-s="{esc(m.strip("()†") or "~")}"><b>{msn_html(m) if m else "—"}</b>{chip}</td>'
    if len(regs) > 1:
        reg_cell = ('<td><span class="twin" title="Same airframe flown under ' + str(len(regs)) + ' registrations">' + str(len(regs)) + ' regs</span>'
                    + ''.join(f'<span class="regline">{esc(r)} <small>{sum(1 for f in fl if f["registration"] == r)}× · {min(f["date"] for f in fl if f["registration"] == r)[:4]}</small></span>' for r in regs) + '</td>')
    else:
        reg_cell = f'<td>{esc(regs[0])}</td>'
    cls = " ".join(x for x in ("repeat" if n > 1 else "", "twinrow" if len(regs) > 1 else "") if x)
    grows.append(f'<tr{rcls(fl, cls)}>{msn_cell}{reg_cell}<td>{tip(ty, 1)}</td><td>{tip(al, 2)}</td>'
                 f'{ccell(fl)}{ncell(round(sum(f["km"] for f in fl)))}<td class="wr">{esc(", ".join(rts))}</td>{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
n_twins = sum(1 for fl in by_frame.values() if len({f['registration'] for f in fl}) > 1)
repeats = sum(1 for fl in by_frame.values() if len(fl) > 1)
def frame_label(fl):
    m = best_msn(fl)
    regs = ' / '.join(dict.fromkeys(f['registration'] for f in fl))
    return (f'MSN {m} · ' if m else '') + f'{regs} · {type_name(fl[0]["aircraft"])}'
yr = lambda fl: int(fl[-1]['date'][:4]) - int(fl[0]['date'][:4])
top_fr = max(by_frame.values(), key=lambda fl: (len(fl), yr(fl)))
gap_fr = max((fl for fl in by_frame.values() if len(fl) > 1), key=yr)
gap_years = yr(gap_fr)
no_reg = sum(1 for f in past if not f['registration'])
regs_page = pagehead('All airframes', 'Airframes',
                     'Every individual airframe you have flown on, identified by its manufacturer serial number (MSN). '
                     'The amber count shows how often you flew it; a blue tag marks an airframe you flew under more than one registration. '
                     'MSN in brackets = likely, not confirmed; † = scrapped, stored or withdrawn from use.'
                     + (f' {plural(no_reg, "flight has", "flights have")} no registration in the log.' if no_reg else '')) + \
    tiles([(len(by_frame), 'Airframes', f'{len(by_reg)} registrations · {n_twins} under two', None), (repeats, 'Flown more than once', f'{sum(len(fl) for fl in by_frame.values() if len(fl) > 1)} flights in total', None),
           (f'{len(top_fr)}×', 'Most flown', esc(frame_label(top_fr)), None),
           (f'{gap_years} yrs', 'Longest reunion', f'{esc(frame_label(gap_fr))} · {gap_fr[0]["date"][:4]} and {gap_fr[-1]["date"][:4]}', None)]) + \
    table('tg', [('MSN', '', ''), ('Registration', '', ''), ('Type', '', ''), ('Airline', '', ''), ('Flights', 'n', ''), ('Total km', 'n', ''),
                 ('Flights on it', '', ''), ('First', 's', 'ascending'), ('Last', 's', '')], grows, 'aircraft',
          'Type a registration, type, airline or airport',
          extra_tools='<label class="toggle"><input type="checkbox" data-only-for="tg">Only repeats</label>')

# ---------- airlines ----------
by_al = collections.defaultdict(list)
for f in past: by_al[airline(f['flight'])].append(f)
lrows = []
for name, fl in sorted(by_al.items(), key=lambda x: (-len(x[1]), x[0])):
    n = len(fl); akm = round(sum(f['km'] for f in fl))
    code = ', '.join(k for k, _ in collections.Counter(airline_code(f['flight']) for f in fl).most_common())
    nroutes = len({rid(f['dept'], f['arr']) for f in fl})
    naps = len({c for f in fl for c in (f['dept'], f['arr'])})
    ty = [k for k, _ in collections.Counter(type_name(f['aircraft']) for f in fl).most_common()]
    lf = max(fl, key=lambda f: f['km'])
    lrows.append(f'<tr{rcls(fl)}><td><b>{name_html(name)}</b></td><td>{esc(code)}</td>{ccell(fl)}{ncell(round(n / N * 1000), f"{n / N:.1%}")}'
                 f'{ncell(akm)}{ncell(nroutes)}{ncell(naps)}<td data-s="{len(ty)}">{expander(ty, 'aircraft types', stack=True)}</td>'
                 f'<td data-s="{round(lf["km"])}">{esc(lf["flight"])} {lf["dept"]}–{lf["arr"]}</td>{dcell(fl[0]["date"])}{dcell(fl[-1]["date"])}</tr>')
al_counts = collections.Counter({k: len(v) for k, v in by_al.items()})
top_al, top_al_n = al_counts.most_common(1)[0]
km_al = max(by_al, key=lambda k: sum(f['km'] for f in by_al[k]))
new_al = max(by_al, key=lambda k: (by_al[k][0]['date'], k))
airlines_page = pagehead('All airlines', 'Airlines', 'Airlines are counted by flight number, so a codeshare or regional '
                         'partner flight counts for the airline on your ticket. Brands that fly under several codes count as one airline: '
                         'easyJet (EZY, EZS, EJU), AirAsia (AK, FD, D7, Z2) and Vietjet (VJ, VZ). † = airline no longer flying.') + \
    tiles([(len(by_al), 'Airlines', f'{sum(1 for a in by_al if a.endswith("†"))} no longer flying', None), (top_al_n, 'Most flown', f'{esc(top_al)} · {top_al_n / N:.0%} of flights', None),
           (fmt(round(sum(f['km'] for f in by_al[km_al]))), 'Most km', esc(km_al), None),
           (by_al[new_al][0]['date'][:4], 'Newest airline', f"{esc(new_al)} · {ymd(by_al[new_al][0]['date'])}", None)]) + \
    table('tl', [('Airline', '', ''), ('Codes', '', ''), ('Flights', 'n', 'descending'), ('Share', 'n', ''), ('Total km', 'n', ''),
                 ('Routes', 'n', ''), ('Airports', 'n', ''), ('Aircraft', 'nl', ''), ('Longest flight', 'nl', ''),
                 ('First', 's', ''), ('Last', 's', '')], lrows, 'airlines', 'Type an airline, code or aircraft type')

# ---------- write ----------
OUT = os.path.join(ROOT, 'public')
pages = {'index': ("Janco's Flight Log", summary), 'flights': ('Flights · Janco\'s Flight Log', flights_page),
         'airports': ('Airports · Janco\'s Flight Log', airports_page), 'routes': ('Routes · Janco\'s Flight Log', routes_page),
         'aircraft': ('Aircraft · Janco\'s Flight Log', aircraft_page),
         'airframes': ('Airframes · Janco\'s Flight Log', regs_page), 'airlines': ('Airlines · Janco\'s Flight Log', airlines_page)}
for p, (title, body) in pages.items():
    open(os.path.join(OUT, f'{p}.html'), 'w', encoding='utf-8').write(layout(p, title, body))
print(f'Built {len(pages)} pages: {len(flown)} flown + {len(planned)} planned flights, {fmt(total_km)} km, {len(codes)} airports, '
      f'{len(by_route)} routes, {len(by_type)} types, {len(by_reg)} registrations, {len(by_al)} airlines')
