"""
Power BI Partner Performance Report - asset builder  (synthetic-data demo)
==========================================================================

The real report is a confidential .pbix. This script generates a SYNTHETIC
sample dataset plus two SVG visuals used in the README:

    data/sample_partners.csv     synthetic star-schema fact rows
    assets/dashboard_mockup.svg  mock report page (KPIs + bar + table)
    assets/data_model.svg        star-schema diagram

Run:  python build_assets.py
Author: Sabbir | github.com/sab-bir08
"""
from __future__ import annotations
import calendar
import datetime as dt
import random
from pathlib import Path
from xml.sax.saxutils import escape as esc

ROOT = Path(__file__).resolve().parent
DATA, ASSETS = ROOT / "data", ROOT / "assets"
SEED = 8
REGIONS = {"North": ["Leeds", "Manchester", "Newcastle"],
           "South": ["London", "Bristol", "Brighton"]}
WORDS_A = ["Riverside", "Metro", "Coastal", "Summit", "Oakwood", "Crown",
           "Harbour", "Vertex", "Maple", "Beacon", "Willow", "Granite",
           "Aurora", "Halcyon", "Cedar", "Sterling", "Linden", "Quay"]
WORDS_B = ["Retail", "Foods", "Motors", "Pharmacy", "Leisure", "Trading",
           "Wholesale", "Services"]
INK, MUTED, CARD, ACCENT = "#1f2937", "#6b7280", "#f8fafc", "#2563eb"
NORTH, SOUTH = "#2563eb", "#0891b2"


def month_labels(n=6):
    today = dt.date.today().replace(day=1)
    out, y, m = [], today.year, today.month
    for _ in range(n):
        out.append(f"{calendar.month_abbr[m]}-{str(y)[2:]}")
        m -= 1
        if m == 0:
            m, y = 12, y - 1
    return list(reversed(out))


def make_data():
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    months = month_labels(6)
    rows, partners = [], []
    for i in range(24):
        team = "North" if i % 2 == 0 else "South"
        partners.append((1000 + i, f"{rng.choice(WORDS_A)} {rng.choice(WORDS_B)} (#{1000+i})",
                         team, rng.choice(REGIONS[team]), rng.uniform(500, 4200),
                         rng.uniform(-0.04, 0.06)))
    for mo_i, mo in enumerate(months):
        for mid, name, team, region, base, tr in partners:
            res = max(0, base * (1 + tr) ** mo_i * (1 + rng.gauss(0, 0.08)))
            rows.append((mo, mid, name, team, region, round(res, 2),
                         int(res / rng.uniform(1.5, 4))))
    header = "Month,MID,Partner,Team,Region,Residual,Transactions\n"
    body = "\n".join(",".join(str(c) for c in r) for r in rows)
    (DATA / "sample_partners.csv").write_text(header + body, encoding="utf-8")
    return months, rows


def _hdr(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
            f'<rect width="{w}" height="{h}" fill="#eef2f7"/>')


def dashboard_mockup(months, rows):
    W, H = 760, 460
    total = sum(r[5] for r in rows)
    latest = sum(r[5] for r in rows if r[0] == months[-1])
    first = sum(r[5] for r in rows if r[0] == months[0])
    mom = 100 * (latest - first) / first
    partners = len({r[1] for r in rows})
    by_region = {}
    for r in rows:
        by_region[r[4]] = by_region.get(r[4], 0) + r[5]
    by_team = {"North": 0.0, "South": 0.0}
    for r in rows:
        by_team[r[3]] += r[5]

    s = [_hdr(W, H)]
    # title bar
    s.append(f'<rect x="0" y="0" width="{W}" height="44" fill="{INK}"/>')
    s.append(f'<text x="20" y="28" font-size="16" font-weight="700" fill="#fff">Partner Performance</text>')
    s.append(f'<text x="{W-20}" y="27" font-size="11" text-anchor="end" fill="#cbd5e1">Row-level security: showing North + South</text>')
    # slicer panel
    s.append(f'<rect x="14" y="58" width="150" height="{H-72}" rx="8" fill="#fff"/>')
    s.append(f'<text x="28" y="82" font-size="12" font-weight="700" fill="{INK}">Filters</text>')
    for j, (lab, val) in enumerate([("Team", "All"), ("Region", "All"),
                                    ("Month", months[-1]), ("Manager", "All")]):
        y = 104 + j * 46
        s.append(f'<text x="28" y="{y}" font-size="10" fill="{MUTED}">{esc(lab)}</text>')
        s.append(f'<rect x="28" y="{y+8}" width="122" height="22" rx="4" fill="{CARD}" stroke="#e5e7eb"/>')
        s.append(f'<text x="36" y="{y+23}" font-size="10" fill="{INK}">{esc(str(val))}</text>')
    # KPI cards
    kpis = [(f"&#163;{total/1000:,.0f}k", "Total residual"),
            (f"{partners}", "Active partners"),
            (f"&#163;{total/partners:,.0f}", "Avg / partner"),
            (f"{mom:+.1f}%", "MoM growth")]
    cx = 178
    for v, lab in kpis:
        s.append(f'<rect x="{cx}" y="58" width="138" height="72" rx="8" fill="#fff"/>')
        s.append(f'<text x="{cx+14}" y="98" font-size="22" font-weight="700" fill="{INK}">{v}</text>')
        s.append(f'<text x="{cx+14}" y="116" font-size="10" fill="{MUTED}">{esc(lab)}</text>')
        cx += 146
    # bar chart - residual by region
    bx, by, bw, bh = 178, 146, 350, 286
    s.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="#fff"/>')
    s.append(f'<text x="{bx+16}" y="{by+26}" font-size="12" font-weight="700" fill="{INK}">Residual by region</text>')
    items = sorted(by_region.items(), key=lambda kv: -kv[1])
    vmax = max(v for _, v in items)
    for j, (reg, val) in enumerate(items):
        yy = by + 44 + j * 38
        bl = (bw - 130) * val / vmax
        team = "North" if reg in REGIONS["North"] else "South"
        col = NORTH if team == "North" else SOUTH
        s.append(f'<text x="{bx+16}" y="{yy+14}" font-size="11" fill="{INK}">{esc(reg)}</text>')
        s.append(f'<rect x="{bx+96}" y="{yy}" width="{bl:.0f}" height="18" rx="3" fill="{col}"/>')
        s.append(f'<text x="{bx+96+bl+6:.0f}" y="{yy+14}" font-size="10" fill="{MUTED}">&#163;{val/1000:,.0f}k</text>')
    # team split (right card)
    tx, ty, tw, th = 540, 146, 206, 286
    s.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="8" fill="#fff"/>')
    s.append(f'<text x="{tx+16}" y="{ty+26}" font-size="12" font-weight="700" fill="{INK}">Residual by team</text>')
    tot = by_team["North"] + by_team["South"]
    yy = ty + 50
    for team, col in [("North", NORTH), ("South", SOUTH)]:
        frac = by_team[team] / tot
        s.append(f'<rect x="{tx+16}" y="{yy}" width="20" height="20" fill="{col}"/>')
        s.append(f'<text x="{tx+44}" y="{yy+15}" font-size="11" fill="{INK}">{team}  {frac*100:.0f}%</text>')
        s.append(f'<rect x="{tx+16}" y="{yy+26}" width="174" height="12" rx="6" fill="#eef2f7"/>')
        s.append(f'<rect x="{tx+16}" y="{yy+26}" width="{174*frac:.0f}" height="12" rx="6" fill="{col}"/>')
        yy += 62
    s.append(f'<text x="{tx+16}" y="{ty+th-44}" font-size="10" fill="{MUTED}">Managers only see their</text>')
    s.append(f'<text x="{tx+16}" y="{ty+th-28}" font-size="10" fill="{MUTED}">own team via RLS roles.</text>')
    s.append('</svg>')
    return "\n".join(s)


def data_model_svg():
    W, H = 760, 380
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    s.append(f'<text x="24" y="30" font-size="16" font-weight="700" fill="{INK}">Star schema &amp; row-level security</text>')

    def table(x, y, title, fields, color):
        w, rh = 168, 20
        h = 30 + rh * len(fields)
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{color}" stroke-width="1.6"/>',
               f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="8" fill="{color}"/>',
               f'<rect x="{x}" y="{y+13}" width="{w}" height="13" fill="{color}"/>',
               f'<text x="{x+12}" y="{y+18}" font-size="12" font-weight="700" fill="#fff">{esc(title)}</text>']
        for i, f in enumerate(fields):
            out.append(f'<text x="{x+12}" y="{y+44+i*rh}" font-size="11" fill="{INK}">{esc(f)}</text>')
        return "\n".join(out), (x + w / 2, y + h / 2), (x, y, w, h)

    fact, fc, _ = table(296, 150, "fact_Earnings",
                        ["MID  (fk)", "DateKey  (fk)", "ManagerKey  (fk)",
                         "Residual", "Turnover", "Transactions"], "#1f2937")
    dimP, pc, _ = table(40, 60, "dim_Partner", ["MID  (pk)", "Partner", "Sector"], NORTH)
    dimD, dc, _ = table(40, 250, "dim_Date", ["DateKey (pk)", "Date", "Month", "Year"], "#16a34a")
    dimM, mc, _ = table(560, 150, "dim_Manager",
                       ["ManagerKey (pk)", "Manager", "Team", "UserEmail"], "#b45309")
    for (x1, y1) in [pc, dc, mc]:
        s.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{fc[0]:.0f}" y2="{fc[1]:.0f}" stroke="#94a3b8" stroke-width="1.5"/>')
    s += [dimP, dimD, dimM, fact]
    s.append(f'<rect x="556" y="300" width="190" height="58" rx="8" fill="#fff7ed" stroke="#b45309"/>')
    s.append(f'<text x="568" y="320" font-size="10.5" fill="#b45309" font-weight="700">RLS on dim_Manager[Team]</text>')
    s.append(f'<text x="568" y="336" font-size="10" fill="#92400e">North role -&gt; Team = "North"</text>')
    s.append(f'<text x="568" y="350" font-size="10" fill="#92400e">South role -&gt; Team = "South"</text>')
    s.append('</svg>')
    return "\n".join(s)


def main():
    months, rows = make_data()
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "dashboard_mockup.svg").write_text(dashboard_mockup(months, rows), encoding="utf-8")
    (ASSETS / "data_model.svg").write_text(data_model_svg(), encoding="utf-8")
    print(f"OK - {len(rows)} sample rows, dashboard_mockup.svg, data_model.svg")


if __name__ == "__main__":
    main()
