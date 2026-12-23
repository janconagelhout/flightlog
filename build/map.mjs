// Renders the route map as a static SVG.
// Input (stdin): {routes:[[lon1,lat1,lon2,lat2,count,id]], airports:[[lon,lat,code,count]], labels:[[code,dx,dy]]}
// Output (stdout): {svg, bbox:{routeId:[x0,y0,x1,y1]}, size:[W,H]}
import {geoNaturalEarth1, geoPath, geoGraticule10} from 'd3-geo';
import {feature} from 'topojson-client';
import fs from 'fs';
import {fileURLToPath} from 'url';

const here = fileURLToPath(new URL('.', import.meta.url));
const LAND = JSON.parse(fs.readFileSync(here + '../data/land-110m.json'));
const D = JSON.parse(fs.readFileSync(0, 'utf8'));
const W = 1120, H = 520;
const proj = geoNaturalEarth1().rotate([-30, 0]).fitExtent([[20, 20], [W - 20, H - 20]],
  {type: 'MultiPoint', coordinates: [[-95, 48], [140, 40], [-80, -3], [115, -8], [-15, 64]]});
const path = geoPath(proj).digits(1);
const NS = 'vector-effect="non-scaling-stroke"';
const bbox = {};
const AIRPORTS = D.mode === 'airports';  // pin map: faint routes, clickable airport pins
const pos = {};

let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="World map of every route flown">`;
s += `<path d="${path(geoGraticule10())}" fill="none" stroke="var(--line)" stroke-width=".5" opacity=".6" ${NS}/>`;
s += `<path d="${path(feature(LAND, LAND.objects.land))}" fill="var(--land)" stroke="var(--coast)" stroke-width=".6" ${NS}/>`;
s += `<g fill="none" stroke-linecap="round"${AIRPORTS ? ' opacity=".18" pointer-events="none"' : ''}>`;
D.routes.sort((a, b) => a[4] - b[4]).forEach(r => {
  const n = r[4], id = r[5];
  const line = {type: 'LineString', coordinates: [[r[0], r[1]], [r[2], r[3]]]};
  bbox[id] = path.bounds(line).flat().map(v => +v.toFixed(1));
  const dash = r[6] ? 'stroke-dasharray="4 4" ' : '';
  s += `<path data-route="${id}" ${dash}d="${path(line)}" stroke="var(${r[6] ? '--plan' : n >= 6 ? '--amber' : '--sky'})" ` +
       `stroke-width="${Math.min(.8 + n * .18, 3.2).toFixed(2)}" opacity="${r[6] ? .95 : Math.min(.35 + n * .08, .95).toFixed(2)}" ${NS}><title>${id.replace('-', ' ⇄ ')}: ${n}×</title></path>`;
});
s += '</g><g>';
D.airports.sort((a, b) => b[3] - a[3]).forEach(([lon, lat, c, n, planned, label]) => {
  const p = proj([lon, lat]);
  pos[c] = [+p[0].toFixed(1), +p[1].toFixed(1)];
  if (AIRPORTS) {
    const r = Math.min(3 + Math.sqrt(n) * .6, 11).toFixed(1);
    s += `<circle class="pin" data-ap="${c}" data-r="${r}" cx="${pos[c][0]}" cy="${pos[c][1]}" r="${r}" fill="var(${planned ? '--plan' : n >= 15 ? '--hot' : '--amber'})" ` +
         `fill-opacity=".85" stroke="var(--bg)" stroke-width="1" ${NS}><title>${c} · ${label || ''}: ${n} flights</title></circle>`;
  } else {
    const r = Math.min(1.6 + Math.sqrt(n) * .45, 8).toFixed(1);
    s += `<circle data-ap="${c}" data-r="${r}" cx="${pos[c][0]}" cy="${pos[c][1]}" r="${r}" fill="var(--ink)" opacity=".9"><title>${c}: ${n} flights</title></circle>`;
  }
});
s += '</g><g>';
// Place labels greedily: try right, left, above, below; skip spots that overlap an earlier label or pin
const boxes = [];
const hit = b => boxes.some(o => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
D.labels.forEach(lab => {
  const c = Array.isArray(lab) ? lab[0] : lab;
  const a = D.airports.find(x => x[2] === c); if (!a) return;
  const p = proj([a[0], a[1]]), w = 24, h = 10;
  const cands = Array.isArray(lab) ? [[lab[1], lab[2]]] : [[6, 4], [-6 - w, 4], [-w / 2, -6], [-w / 2, 14], [6, -6], [6, 14], [-6 - w, -6], [-6 - w, 14]];
  let pick = cands.find(([dx, dy]) => !hit([p[0] + dx, p[1] + dy - h, p[0] + dx + w, p[1] + dy])) || cands[0];
  const [dx, dy] = pick;
  boxes.push([p[0] + dx, p[1] + dy - h, p[0] + dx + w, p[1] + dy]);
  s += `<text data-x="${p[0].toFixed(1)}" data-y="${p[1].toFixed(1)}" data-dx="${dx}" data-dy="${dy}" x="${(p[0] + dx).toFixed(1)}" y="${(p[1] + dy).toFixed(1)}" ` +
       `fill="var(--amber)" font-family="IBM Plex Mono,monospace" font-size="13" font-weight="500" paint-order="stroke" stroke="var(--bg)" stroke-width="3" stroke-linejoin="round">${c}</text>`;
});
s += '</g></svg>';
process.stdout.write(JSON.stringify({svg: s, bbox, pos, size: [W, H]}));
