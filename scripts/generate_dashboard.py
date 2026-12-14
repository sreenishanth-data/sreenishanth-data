import json
import base64
import math
import textwrap
import re

from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads(
        (ROOT / "config" / f"{name}.json").read_text(
            encoding="utf-8"
        )
    )


p = load("profile")
a = load("about-me")
f = load("focus-areas")
t = load("technologies")
pr = load("projects")
g = load("graphics")
s = load("statistics")
c = load("theme")["colors"]

out = ROOT / g["output"]["directory"]
out.mkdir(parents=True, exist_ok=True)

metrics = ROOT / s["output"]["metrics_file"]

m = (
    json.loads(metrics.read_text(encoding="utf-8"))
    if metrics.exists()
    else {}
)

alias = {
    "python.svg": "python-original.svg",
    "kafka.svg": "apachekafka-original.svg",
    "airflow.svg": "apacheairflow-original.svg",
    "aws.svg": "AWS.svg"
}

icons = {
    item["name"]: item["icon"]
    for item in t["items"]
}

icons["Pandas"] = "assets/icons/pandas-original.svg"


# -------------------------------------------------
# GRAPHICS AND TECHNOLOGY ICONS
# -------------------------------------------------

def img(path, x, y, w, h):

    q = ROOT / path

    if not q.exists():
        q = q.with_name(alias.get(q.name, q.name))

    if not q.exists():
        raise FileNotFoundError(f"Missing asset: {q}")

    if q.suffix.lower() == ".svg":

        mime = "image/svg+xml"
        source = q.read_text(encoding="utf-8")

        # Improve dark Kafka icon visibility.
        if "kafka" in q.name.lower():
            source = re.sub(
                r'fill=["\'](?!none["\'])[^"\']+["\']',
                'fill="#FFFFFF"',
                source,
                flags=re.IGNORECASE
            )

            source = source.replace(
                "<svg ",
                '<svg fill="#FFFFFF" ',
                1
            ) if not re.search(
                r'<svg\b[^>]*\bfill=',
                source
            ) else source

        # Improve AWS and Pandas dark colors.
        if (
            "aws" in q.name.lower()
            or "amazonwebservices" in q.name.lower()
            or "pandas" in q.name.lower()
        ):
            source = re.sub(
                r'#(?:232f3e|252f3e|252f3f|'
                r'130654|150458|000000|000)\b',
                "#FFFFFF",
                source,
                flags=re.IGNORECASE
            )

        data = source.encode("utf-8")

    else:
        mime = "image/png"
        data = q.read_bytes()

    encoded = base64.b64encode(data).decode()

    return (
        f'<image x="{x}" y="{y}" '
        f'width="{w}" height="{h}" '
        f'href="data:{mime};base64,{encoded}" '
        'preserveAspectRatio="xMidYMid meet"/>'
    )


# -------------------------------------------------
# TEXT RENDERING
# -------------------------------------------------

def txt(
    x, y, value, size=18,
    color=None, weight=400, anchor="start"
):

    return (
        f'<text x="{x}" y="{y}" '
        f'font-size="{size}" '
        f'fill="{color or c["text_primary"]}" '
        f'font-weight="{weight}" '
        f'text-anchor="{anchor}">'
        f'{escape(str(value))}</text>'
    )


def lines(x, y, value, width, size=18, step=23):

    return "".join(
        txt(x, y + i * step, line, size)
        for i, line in enumerate(
            textwrap.wrap(str(value), width)
        )
    )


# -------------------------------------------------
# PREMIUM NEON PANEL
# -------------------------------------------------

def panel(w, h, title=""):

    body = (
        f'<rect x="3" y="3" '
        f'width="{w-6}" height="{h-6}" '
        'rx="14" fill="url(#panel)" '
        'stroke="#C45CFF" stroke-width="2"/>'

        f'<rect x="3" y="3" '
        f'width="{w-6}" height="{h-6}" '
        'rx="14" fill="none" '
        'stroke="#A855F7" stroke-width="5" '
        'opacity=".18"/>'
    )

    if title:
        body += (
            f'<path d="M5 40 H{w-5}" '
            'stroke="#A855F7" opacity=".65"/>'
            + txt(16, 28, title, 23, weight=700)
        )

    return body


# -------------------------------------------------
# SVG FILE GENERATOR
# -------------------------------------------------

def save(name, w, h, body):

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="{w*2}"
     height="{h*2}"
     viewBox="0 0 {w} {h}"
     font-family="Arial,Helvetica,sans-serif">

    <defs>

        <linearGradient id="panel"
                        x1="0%" y1="0%"
                        x2="0%" y2="100%">
            <stop stop-color="#1B102E"/>
            <stop offset="1" stop-color="#080611"/>
        </linearGradient>

        <linearGradient id="metal"
                        x1="0%" y1="0%"
                        x2="0%" y2="100%">
            <stop stop-color="#FFFFFF"/>
            <stop offset=".45" stop-color="#E2E8F0"/>
            <stop offset="1" stop-color="#94A3B8"/>
        </linearGradient>

        <linearGradient id="purple"
                        x1="0%" y1="0%"
                        x2="0%" y2="100%">
            <stop stop-color="#F0ABFC"/>
            <stop offset=".45" stop-color="#C084FC"/>
            <stop offset="1" stop-color="#9333EA"/>
        </linearGradient>

    </defs>

    <rect width="100%"
          height="100%"
          fill="{c['background']}"/>

    {body}

</svg>
"""

    (out / f"{name}.svg").write_text(
        svg,
        encoding="utf-8"
    )


# -------------------------------------------------
# CLICKABLE README IMAGE
# -------------------------------------------------

def tag(name, width, url=None):

    value = (
        f'<img src="assets/dashboard/{name}.svg" '
        f'width="{width}" '
        f'alt="{name.replace("-", " ")}">'
    )

    if url:
        return (
            f'<a href="{escape(url, quote=True)}">'
            f'{value}</a>'
        )

    return value


# -------------------------------------------------
# HEADER
# -------------------------------------------------

P = p["profile"]
links = p["links"]

body = (
    img(g["header"]["background"], 0, 0, 1600, 205)
    + img(g["header"]["globe"], 0, 0, 370, 205)
    + img(g["header"]["vehicle"], 1190, 0, 410, 205)
)

name_parts = P["name"].split(maxsplit=1)

first_name = escape(name_parts[0])

last_name = (
    escape(name_parts[1])
    if len(name_parts) > 1
    else ""
)

body += f"""
<text x="800" y="76"
      text-anchor="middle"
      font-size="67"
      font-weight="900"
      font-style="italic">
    <tspan fill="url(#metal)">{first_name}</tspan>
    <tspan fill="url(#purple)"> {last_name}</tspan>
</text>
"""

body += txt(
    800, 119,
    P["education"] + " | " + str(P["graduation_year"]),
    31,
    weight=700,
    anchor="middle"
)

body += """
<rect x="495" y="137"
      width="610" height="48"
      rx="24"
      fill="#100A20"
      stroke="#00E5FF"
      stroke-width="2"/>
"""

body += txt(
    800, 169,
    P["headline"],
    25,
    weight=700,
    anchor="middle"
)

save("header", 1600, 205, body)


# -------------------------------------------------
# TECHNOLOGY CARDS
# -------------------------------------------------

for item in t["items"]:

    name = item["name"]

    body = (
        panel(250, 94)
        + img(item["icon"], 100, 8, 50, 50)
        + txt(
            125, 81, name, 23,
            weight=700,
            anchor="middle"
        )
    )

    save(
        "tech-" + name.lower().replace(" ", "-"),
        250, 94, body
    )


# -------------------------------------------------
# ABOUT ME
# -------------------------------------------------

body = panel(390, 222, a["title"])

body += (
    '<rect x="15" y="54" '
    'width="3" height="145" '
    'rx="1.5" fill="#00E5FF"/>'
)

body += lines(
    27, 64,
    a["description"],
    41, 17, 22
)

save("about", 390, 222, body)


# -------------------------------------------------
# KEY FOCUS AREAS
# -------------------------------------------------

body = panel(390, 222, f["title"])

for i, value in enumerate(f["items"]):

    body += txt(
        15, 65 + i * 25,
        "✓", 20, "#00E5FF"
    )

    body += txt(
        40, 65 + i * 25,
        value, 16
    )

save("focus", 390, 222, body)


# -------------------------------------------------
# DYNAMIC GITHUB STATISTICS
# -------------------------------------------------

body = panel(
    390, 222,
    s["statistics"]["title"]
)

statistics = [
    ("Repos", "repositories"),
    ("Commits", "commits"),
    ("Stars", "stars"),
    ("Forks", "forks")
]

for j, (label, key) in enumerate(statistics):

    x = 49 + j * 97

    body += txt(
        x, 85, label, 17,
        anchor="middle"
    )

    body += txt(
        x, 122,
        m.get(key, "—"),
        30, "#00E5FF",
        700, "middle"
    )

    if j < 3:
        body += (
            f'<path d="M{x+48} 64 V132" '
            'stroke="#A855F7" opacity=".45"/>'
        )

body += (
    '<path d="M16 148 H374" '
    'stroke="#A855F7" opacity=".5"/>'
)

body += txt(
    18, 180,
    "Total Contributions", 20
)

body += txt(
    365, 180,
    m.get("total_contributions", "—"),
    30, "#00E5FF", 700, "end"
)

save("statistics", 390, 222, body)


# -------------------------------------------------
# MOST USED LANGUAGES
# -------------------------------------------------

body = panel(
    390, 222,
    s["languages"]["title"]
)

langs = m.get("languages", {})
total = sum(langs.values())
offset = 0

body += (
    '<circle cx="90" cy="130" r="55" '
    'fill="none" stroke="#302044" '
    'stroke-width="24"/>'
)

language_items = sorted(
    langs.items(),
    key=lambda item: item[1],
    reverse=True
)

if len(language_items) > 5:

    other = sum(
        value
        for _, value in language_items[4:]
    )

    language_items = (
        language_items[:4]
        + [("Other", other)]
    )

colors = s["languages"]["colors"]

for j, (name, value) in enumerate(language_items):

    frac = value / total if total else 0

    color = colors[j % len(colors)]

    circumference = 2 * math.pi * 55

    body += (
        '<circle cx="90" cy="130" r="55" '
        f'fill="none" stroke="{color}" '
        'stroke-width="24" '
        f'stroke-dasharray="'
        f'{frac*circumference} {circumference}" '
        f'stroke-dashoffset="'
        f'{-offset*circumference}" '
        'transform="rotate(-90 90 130)"/>'
    )

    offset += frac

    body += txt(
        170, 75 + j * 26,
        name, 15, color
    )

    body += txt(
        375, 75 + j * 26,
        f"{frac:.0%}",
        15, anchor="end"
    )

if not total:

    body += lines(
        170, 110,
        "No language data yet"
        if metrics.exists()
        else "Awaiting GitHub data",
        23, 16
    )

save("languages", 390, 222, body)


# -------------------------------------------------
# FEATURED PROJECTS
# -------------------------------------------------

save(
    "projects-heading",
    1600, 42,
    panel(1600, 42)
    + txt(18, 29, pr["title"], 25, weight=700)
)

for item in pr["items"]:

    body = panel(520, 165)

    body += img(
        item["image"],
        10, 10, 140, 140
    )

    body += lines(
        160, 28,
        item["name"],
        31, 21, 23
    )

    body += lines(
        160, 78,
        item["description"],
        42, 16, 19
    )

    technologies = item["technologies"]

    spacing = 345 / max(len(technologies), 1)

    for j, name in enumerate(technologies):

        x = 160 + j * spacing

        body += img(
            icons[name],
            x, 135, 19, 19
        )

        body += txt(
            x + 22, 150,
            name, 14
        )

    save(item["id"], 520, 165, body)


# -------------------------------------------------
# CONTRIBUTION ACTIVITY — LAST 12 WEEKS
# -------------------------------------------------

body = panel(950, 190, "Contribution Activity (Last 12 Weeks)")
days = m.get("contributions", [])
palette = s["contributions"]["colors"]
for col in range(12):
    for row in range(7):
        idx = col * 7 + row
        val = days[idx] if idx < len(days) else None
        color = palette[min(len(palette)-1, 4, val)] if isinstance(val, int) and val >= 0 else "#211334"
        body += f'<rect x="{95+col*24}" y="{46+row*20}" width="17" height="17" rx="2" fill="{color}"/>'
for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
    body += txt(25, 59+row*20, label, 15)
body += txt(465, 78, "12 weeks of activity", 22, weight=700)
body += txt(465, 106, "Each square represents one day", 18)
body += txt(465, 151, "Less", 16)
for j, color in enumerate(palette[:5]):
    body += f'<rect x="{520+j*24}" y="135" width="18" height="18" rx="2" fill="{color}"/>'
body += txt(650, 151, "More", 16)
if not days:
    body += txt(930, 29, "Awaiting GitHub data", 13, anchor="end")
save("contributions", 950, 190, body)

# Four independently clickable slices of a single Quick Links panel.
quick_links = ["repositories", "linkedin", "projects", "learning"]
quick_body = panel(720, 190, "Quick Links")
for j, key in enumerate(quick_links):
    x = j * 180
    label = "LinkedIn" if key == "linkedin" else key.title()
    quick_body += f'<rect x="{x+8}" y="65" width="164" height="96" rx="12" fill="url(#panel)" stroke="#C084FC" stroke-width="2"/>'
    quick_body += txt(x+90, 104, "↗" if links.get(key) else "·", 25, "#00E5FF", 700, "middle")
    quick_body += txt(x+90, 137, label, 20, weight=700, anchor="middle")
# Generate the shared artwork, then crop it into equal SVG viewports.
save("quick-links", 720, 190, quick_body)
quick_svg = (out / "quick-links.svg").read_text(encoding="utf-8")
for j, key in enumerate(quick_links):
    tile = quick_svg.replace('width="1440"', 'width="360"', 1).replace('viewBox="0 0 720 190"', f'viewBox="{j*180} 0 180 190"', 1)
    # Use explicit background dimensions so cropped viewports retain the background.
    tile = tile.replace('width="100%"', 'width="720"', 1).replace('height="100%"', 'height="190"', 1)
    (out / f"link-{key}.svg").write_text(tile, encoding="utf-8")


# -------------------------------------------------
# PERMANENT COMPACT README LAYOUT
# -------------------------------------------------

# Compose existing vector panels into one opaque 16:9 canvas.
import xml.etree.ElementTree as ET

parts = []
def place(name, x, y, w, h):
    # Nested SVG viewports isolate component gradients and preserve vector text.
    source = (out / f"{name}.svg").read_text(encoding="utf-8").strip()
    source = re.sub(r'\bwidth="[^"]+"', f'width="{w}"', source, count=1)
    source = re.sub(r'\bheight="[^"]+"', f'height="{h}"', source, count=1)
    source = source.replace('<svg ', f'<svg x="{x}" y="{y}" preserveAspectRatio="none" ', 1)
    # SVG IDs are document-global, even inside nested SVG elements.
    for ident in ('panel', 'metal', 'purple'):
        unique = name + '-' + ident
        source = source.replace(f'id="{ident}"', f'id="{unique}"')
        source = source.replace(f'url(#{ident})', f'url(#{unique})')
    parts.append(source)

place('header', 0, 0, 1600, 205)
for j, item in enumerate(t['items']):
    place('tech-' + item['name'].lower().replace(' ', '-'), 12+j*264, 211, 256, 94)
for j, name in enumerate(['about','focus','statistics','languages']):
    place(name, 10+j*398, 315, 386, 222)
place('projects-heading', 10, 547, 1580, 42)
for j, item in enumerate(pr['items']):
    place(item['id'], 10+j*530, 595, 520, 165)
place('contributions', 10, 770, 930, 120)
place('quick-links', 950, 770, 640, 120)
canvas = '<svg xmlns="http://www.w3.org/2000/svg" width="3200" height="1800" viewBox="0 0 1600 900"><rect width="1600" height="900" fill="#080611"/>' + ''.join(parts) + '</svg>'
ET.fromstring(canvas)
(out / 'dashboard.svg').write_text(canvas, encoding='utf-8')

# Slice the continuous canvas into aligned, independently linked regions.
def slice_tag(name, x, y, w, h, url=None):
    source = canvas.replace('width="3200" height="1800" viewBox="0 0 1600 900"',
        f'width="{w*2}" height="{h*2}" viewBox="{x} {y} {w} {h}"', 1)
    ET.fromstring(source)
    (out / f"slice-{name}.svg").write_text(source, encoding="utf-8")
    width = f"{99*w/1600:.4f}%"
    return tag(f"slice-{name}", width, url)

rows = []
rows.append(slice_tag("header", 0, 0, 1600, 211))
tech = []
for j, item in enumerate(t["items"]):
    left = 0 if j == 0 else 8 + j*264
    right = 1600 if j == len(t["items"])-1 else 8 + (j+1)*264
    tech.append(slice_tag("tech-" + item["name"].lower().replace(" ", "-"),
                          left, 211, right-left, 104, item.get("url")))
rows.append("".join(tech))
rows.append(slice_tag("information", 0, 315, 1600, 280))
projects = []
for j, item in enumerate(pr["items"]):
    left = 0 if j == 0 else 5+j*530
    right = 1600 if j == len(pr["items"])-1 else 5+(j+1)*530
    url = item.get("url") if item.get("status") != "planned" else None
    projects.append(slice_tag(item["id"], left, 595, right-left, 175, url))
rows.append("".join(projects))
# Preserve the contribution panel and divide the quick-links artwork into four tiles.
bottom = [slice_tag("activity", 0, 770, 950, 130)]
for j, key in enumerate(quick_links):
    left = 950+j*160
    right = 1600 if j == 3 else left+160
    bottom.append(slice_tag("quick-"+key, left, 770, right-left, 130, links.get(key)))
rows.append("".join(bottom))
readme = '<p align="center">\n' + '<br>\n'.join(rows) + '\n</p>\n'
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print("Dashboard and selective links generated successfully.")
