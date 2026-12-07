# flightlog

Janco's flight log infographic, served by the Cloudflare Worker `flightlog`
(https://flightlog.janco-nagelhout.workers.dev). Every push to `main` deploys automatically via Workers Builds.

## Update the site

1. Add or edit rows in `data/flights.csv`
   (columns: date YYYYMMDD, time HHMM local, dept, arr, flight, registration, aircraft, class Y/Y+/C/F, seat, alone `*`, msn = manufacturer serial number).
2. Rebuild: `pip install airportsdata && (cd build && npm install) && python3 build/build.py`
   (optional argument: cut-off date YYYYMMDD between flown and planned flights; default today).
3. Commit `data/flights.csv` and `public/index.html` and push to `main`.

`build/build.py` computes every number on the page; `build/map.mjs` renders the route map;
`build/style.css` and `build/tables.js` hold the page styling and table sorting/filtering.

`build/check_airframes.py` looks for the same airframe under two registrations (same MSN, or an earlier/later registration in `data/NOTES.md` that also appears in the log).
