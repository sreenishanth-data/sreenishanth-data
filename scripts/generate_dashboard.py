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
                r'130654|130754|150458|000000|000)\b',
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

def symbol(kind, x, y, size=24, color="#D8A5FF"):
    paths = {
        "repositories": '<path d="M9 19c-4 1-4-2-6-2m12 5v-4c0-1 .3-2 1-3 4-.5 6-2 6-6 0-2-1-3-2-4 0-1 0-2-.5-3-2 0-3 1-4 2a13 13 0 0 0-7 0C7 3 6 2 4 2c-.5 1-.5 2-.5 3C2 6 2 8 2 9c0 4 2 5.5 6 6 .7 1 1 2 1 3v4"/>',
        "linkedin": '<circle cx="5" cy="4" r="2"/><path d="M3 9h4v12H3z M11 9h4v2c3-4 7-2 7 3v7h-4v-7c0-3-3-3-3 0v7h-4z"/>',
        "resume": '<rect x="4" y="2" width="16" height="20" rx="3"/><path d="M8 8h8M8 12h8M8 16h5"/>',
        "learning": '<path d="M12 5C8 2 4 2 2 3v16c4-1 7 0 10 2 3-2 6-3 10-2V3c-4-1-7 0-10 2v16"/>',
        "about": '<circle cx="12" cy="7" r="4"/><path d="M3 22v-3a9 9 0 0 1 18 0v3z"/>',
        "focus": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12 22 2"/>',
        "statistics": '<path d="M3 21v-6h4v6zM10 21V9h4v12zM17 21V3h4v18z"/>',
        "languages": '<path d="m8 5-6 7 6 7m8-14 6 7-6 7M14 3l-4 18"/>',
        "contributions": '<rect x="2" y="5" width="20" height="17" rx="2"/><path d="M7 2v6M17 2v6M2 11h20M7 15h2m3 0h2m3 0h2M7 19h2m3 0h2"/>',
        "quick": '<path d="m10 14 4-4M8 16l-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0m2 10a4 4 0 0 0 6 0l4-4a4 4 0 0 0-6-6l-2 2"/>',
        "projects": '<path d="M4 20l5-2 11-11-3-3L6 15zM14 7l3 3M4 20l-1 1"/>',
        "tech": '<path d="m12 2 10 5-10 5L2 7zM2 12l10 5 10-5M2 17l10 5 10-5"/>'
    }
    return f'<g transform="translate({x} {y}) scale({size/24})" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</g>'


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
            f'<rect x="5" y="5" width="{min(w-10, 290)}" height="34" rx="12" fill="#63218A" opacity=".42"/>'
            f'<path d="M5 40 H{w-5}" '
            'stroke="#A855F7" opacity=".65"/>'
            + symbol({a["title"]:"about", f["title"]:"focus", s["statistics"]["title"]:"statistics", s["languages"]["title"]:"languages", "Contribution Activity (Last 12 Weeks)":"contributions", "Quick Links":"quick"}.get(title,"tech"), 13, 10, 21)
            + txt(43, 28, title, 21, weight=700)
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

    return f'<a href="#">{value}</a>'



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
    + symbol("projects", 18, 8, 24) + txt(53, 29, pr["title"], 25, weight=700)
)

for item in pr["items"]:

    body = panel(520, 165)

    body += '<defs><clipPath id="projectclip"><rect x="10" y="10" width="140" height="140" rx="10"/></clipPath></defs><g clip-path="url(#projectclip)">' + img(item["image"], 10, 10, 140, 140) + '</g><rect x="10" y="10" width="140" height="140" rx="10" fill="none" stroke="#A855F7" stroke-width="2"/>' 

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
        body += f'<rect x="{x-3}" y="130" width="{spacing-5}" height="28" rx="7" fill="#160D28" stroke="#7846A0"/>'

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
quick_links = ["repositories", "linkedin", "resume", "learning"]
quick_body = panel(720, 190, "Quick Links")
for j, key in enumerate(quick_links):
    x = j * 180
    label = "LinkedIn" if key == "linkedin" else key.title()
    quick_body += f'<rect x="{x+8}" y="65" width="164" height="96" rx="12" fill="url(#panel)" stroke="#C084FC" stroke-width="2"/>'
    quick_body += symbol(key, x+73, 75, 34)
    quick_body += txt(x+90, 140, label, 20, weight=700, anchor="middle")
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
    for ident in ('panel', 'metal', 'purple', 'projectclip'):
        unique = name + '-' + ident
        source = source.replace(f'id="{ident}"', f'id="{unique}"')
        source = source.replace(f'url(#{ident})', f'url(#{unique})')
    parts.append(source)

place('header', 0, 0, 1600, 205)
tech_body = panel(1580, 94) + symbol("tech", 20, 33, 27) + txt(137, 55, "Technologies", 24, weight=700, anchor="middle")
for j, item in enumerate(t["items"]):
    x = 250 + j * 220
    tech_body += f'<path d="M{x} 18 V76" stroke="#A855F7" opacity=".65"/>'
    tech_body += img(item["icon"], x+86, 8, 48, 48)
    tech_body += txt(x+110, 79, item["name"], 22, weight=700, anchor="middle")
save("technology-strip", 1580, 94, tech_body)
place("technology-strip", 10, 211, 1580, 94)
for j, name in enumerate(['about','focus','statistics','languages']):
    place(name, 10+j*398, 315, 386, 222)
parts.append('<rect x="12" y="547" width="1576" height="196" rx="15" fill="none" stroke="#C45CFF" stroke-width="2"/>')
place('projects-heading', 10, 547, 1580, 42)
for j, item in enumerate(pr['items']):
    place(item['id'], 10+j*530, 590, 520, 150)
place('contributions', 10, 750, 930, 140)
place('quick-links', 950, 750, 640, 140)
canvas = '<svg xmlns="http://www.w3.org/2000/svg" width="3200" height="1800" viewBox="0 0 1600 900"><rect width="1600" height="900" fill="#080611"/>' + ''.join(parts) + '</svg>'
ET.fromstring(canvas)
(out / 'dashboard.svg').write_text(canvas, encoding='utf-8')


# -------------------------------------------------
# CLICKABLE DASHBOARD SLICES
# -------------------------------------------------

def dashboard_slice(name, x, y, w, h):
    root = ET.fromstring(canvas)

    root.set("width", str(w * 2))
    root.set("height", str(h * 2))
    root.set("viewBox", f"{x} {y} {w} {h}")

    ET.register_namespace(
        "", "http://www.w3.org/2000/svg"
    )

    ET.ElementTree(root).write(
        out / f"{name}.svg",
        encoding="utf-8",
        xml_declaration=True
    )

    return name


def slice_tag(name, x, y, w, h, url=None):
    dashboard_slice(name, x, y, w, h)

    width = f"{w / 1600 * 100:.6f}%"

    return tag(name, width, url)


rows = []

# Header — display only
rows.append(
    slice_tag("view-header", 0, 0, 1600, 211)
)

# Technologies — individual website links
technology_row = [
    slice_tag("view-tech-title", 0, 211, 260, 104)
]

for j, item in enumerate(t["items"]):

    x = 260 + j * 220

    width = 220 if j < 5 else 240

    technology_row.append(
        slice_tag(
            "view-tech-" + item["name"].lower().replace(" ", "-"),
            x, 211, width, 104,
            item.get("url")
        )
    )

rows.append("".join(technology_row))

# About Me, Focus Areas, Statistics and Languages
rows.append(
    slice_tag("view-information", 0, 315, 1600, 232)
)

# Featured Projects heading
rows.append(
    slice_tag("view-project-heading", 0, 547, 1600, 43)
)

# Featured Projects — future repository links
project_row = []

for j, item in enumerate(pr["items"]):

    x = j * 530
    width = 530 if j < 2 else 540

    url = (
        item.get("url")
        if item.get("status") != "planned"
        else None
    )

    project_row.append(
        slice_tag(
            "view-project-" + item["id"],
            x, 590, width, 160, url
        )
    )

rows.append("".join(project_row))

# Contribution Activity and Quick Links
bottom_row = [
    slice_tag(
        "view-contributions",
        0, 750, 950, 150
    )
]

for j, key in enumerate(quick_links):

    x = 950 + j * 160
    width = 160 if j < 3 else 170

    bottom_row.append(
        slice_tag(
            "view-link-" + key,
            x, 750, width, 150,
            links.get(key) or None
        )
    )

rows.append("".join(bottom_row))

# Generate compact README
readme = (
    '<div align="center">\n'
    + '<br>\n'.join(rows)
    + '\n</div>\n'
)

(ROOT / "README.md").write_text(
    readme,
    encoding="utf-8"
)

print(
    "Clickable dashboard generated successfully."
)

