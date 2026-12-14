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
