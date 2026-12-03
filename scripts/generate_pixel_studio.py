"""Render the profile's self-contained SVGs from the local GitHub snapshot."""

from datetime import date, timedelta
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from textwrap import wrap


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "pixel-studio"

GLYPHS = {
    "A": "0e 11 11 1f 11 11 11", "B": "1e 11 11 1e 11 11 1e",
    "C": "0f 10 10 10 10 10 0f", "D": "1c 12 11 11 11 12 1c",
    "E": "1f 10 10 1e 10 10 1f", "F": "1f 10 10 1e 10 10 10",
    "G": "0f 10 10 13 11 11 0f", "H": "11 11 11 1f 11 11 11",
    "I": "1f 04 04 04 04 04 1f", "J": "07 02 02 02 02 12 0c",
    "K": "11 12 14 18 14 12 11", "L": "10 10 10 10 10 10 1f",
    "M": "11 1b 15 15 11 11 11", "N": "11 19 15 13 11 11 11",
    "O": "0e 11 11 11 11 11 0e", "P": "1e 11 11 1e 10 10 10",
    "Q": "0e 11 11 11 15 12 0d", "R": "1e 11 11 1e 14 12 11",
    "S": "0f 10 10 0e 01 01 1e", "T": "1f 04 04 04 04 04 04",
    "U": "11 11 11 11 11 11 0e", "V": "11 11 11 11 11 0a 04",
    "W": "11 11 11 15 15 1b 11", "X": "11 11 0a 04 0a 11 11",
    "Y": "11 11 0a 04 04 04 04", "Z": "1f 01 02 04 08 10 1f",
    "0": "0e 11 13 15 19 11 0e", "1": "04 0c 04 04 04 04 0e",
    "2": "0e 11 01 02 04 08 1f", "3": "1e 01 01 0e 01 01 1e",
    "4": "02 06 0a 12 1f 02 02", "5": "1f 10 10 1e 01 01 1e",
    "6": "0e 10 10 1e 11 11 0e", "7": "1f 01 02 04 08 08 08",
    "8": "0e 11 11 0e 11 11 0e", "9": "0e 11 11 0f 01 01 0e",
    ".": "00 00 00 00 00 0c 0c", ">": "10 08 04 02 04 08 10",
    " ": "00 00 00 00 00 00 00",
}

COLORS = """svg {
  --panel: #161b22;
  --border: #2a3038;
  --text: #f0f6fc;
  --muted: #a4b1c0;
  --accent: #55cf67;
  --empty: #222a35;
  --level1: #0e4429;
  --level2: #006d32;
  --level3: #26a641;
  --level4: #39d353;
}
@media (prefers-color-scheme: light) {
  svg {
    --panel: #f6f8fa;
    --border: #d0d7de;
    --text: #1f2328;
    --muted: #505b68;
    --accent: #1a7632;
    --empty: #e2e8ee;
    --level1: #b1e5ba;
    --level2: #59c370;
    --level3: #309c4a;
    --level4: #176d33;
  }
}
.sans { font-family: system-ui, sans-serif; }
.mono { font-family: "Courier New", monospace; }"""

REDUCED_MOTION = """@media (prefers-reduced-motion: reduce) {
  .animated { animation: none; }
}"""


def svg(width, height, title, description, body, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
  <title id="title">{escape(title)}</title>
  <desc id="description">{escape(description)}</desc>
  <style>
{COLORS}
{extra_css}
{REDUCED_MOTION}
  </style>
{body.strip()}
</svg>
'''


def panel(width, height):
    return (
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12"'
        ' fill="var(--panel)" stroke="var(--border)"/>'
    )


def pixel_text(label, x, y, size, color):
    squares = []
    for index, letter in enumerate(label):
        for row, mask in enumerate(GLYPHS[letter].split()):
            for column in range(5):
                if int(mask, 16) & (16 >> column):
                    left = x + (index * 6 + column) * size
                    top = y + row * size
                    squares.append(f"M{left} {top}h{size}v{size}h-{size}z")
    return (
        f'<path d="{"".join(squares)}" fill="{color}" shape-rendering="crispEdges"'
        f' aria-hidden="true"/>'
    )


def abbreviated(number):
    return f"{number / 1000:.1f}K" if number >= 1000 else str(number)


def pixel_room(profile):
    label = profile["name"].upper()
    nameplate = pixel_text(label, 430 - (len(label) * 6 - 1) * 2, 52, 4, "#302518")

    log = ["$ git log --oneline", *profile["commit_log"][:7]]
    feed_lines = []
    for line, message in enumerate(log * 2):
        color = "#b9c8dd" if message.startswith("$ ") else "#61db83"
        feed_lines.append(
            f'        <text x="343" y="{137 + line * 17}" fill="{color}">{escape(message)}</text>'
        )
    feed = "\n".join(feed_lines)
    colors = [("#2d78bc", "#1b5187"), ("#286a8d", "#1d4f76"),
              ("#673a97", "#47256c"), ("#d95a37", "#a83c25"), ("#e6bf4f", "#a58234")]
    book_sizes = [(684, 140, 28, 36), (716, 132, 20, 44), (740, 140, 12, 36),
                  (756, 139, 12, 37), (772, 128, 8, 48)]
    books = []
    for language, (color, band), (x, y, width, height) in zip(profile["languages"], colors, book_sizes):
        books.append(f'''    <g>
      <title>{escape(language)}</title>
      <rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{color}"/>
      <rect x="{x}" y="{y + 8}" width="{width}" height="4" fill="{band}"/>
    </g>''')
    bookshelf = "\n".join(books)

    falling_rain = "".join(
        f'M{x} {y}h3v{length}h-3z'
        for x, y, length in [(40, 37, 12), (59, 140, 9), (71, 96, 11), (91, 120, 12),
                             (99, 173, 14), (113, 151, 9), (129, 46, 11), (154, 109, 12),
                             (174, 72, 12), (184, 119, 8), (208, 100, 12), (219, 148, 10)]
    )
    style = f"""svg {{
  --wall: #1c2130;
  --stripe: #1e2434;
  --glass: #7c91a5;
  --wood: #694a34;
  --plank: #3c2e25;
  --seam: #32261e;
}}
@media (prefers-color-scheme: light) {{
  svg {{
    --wall: #b2bdca;
    --stripe: #b9c4d0;
    --glass: #729cbf;
    --wood: #9a6c4c;
    --plank: #a68164;
    --seam: #987155;
  }}
}}
.rain {{ animation: rain 1.2s steps(8, end) infinite; }}
.clouds {{ animation: clouds 13s steps(12, end) infinite alternate; }}
.feed {{ animation: feed 15s steps({len(log)}, end) infinite; }}
.steam {{ animation: steam 2.7s steps(6, end) infinite; }}
.leaves {{ transform-origin: 168px 312px; animation: sway 4.2s steps(3) infinite alternate; }}
.lamp {{ animation: lamp 5s infinite alternate; }}
.tail {{ transform-origin: 704px 347px; animation: tail 3.8s steps(4) infinite alternate; }}
.cat {{ animation: breathe 3.3s steps(2, end) infinite alternate; }}
.sleep {{ animation: sleep 3.5s steps(6, end) infinite; }}
@keyframes rain {{ to {{ transform: translate(0, 53px); }} }}
@keyframes clouds {{ to {{ transform: translateX(24px); }} }}
@keyframes feed {{ to {{ transform: translateY(-{len(log) * 17}px); }} }}
@keyframes steam {{ from {{ transform: translateY(5px); opacity: .75; }} to {{ transform: translateY(-8px); opacity: 0; }} }}
@keyframes sway {{ to {{ transform: rotate(4deg); }} }}
@keyframes lamp {{ to {{ opacity: .065; }} }}
@keyframes tail {{ to {{ transform: rotate(-11deg); }} }}
@keyframes breathe {{ to {{ transform: translateY(-2px); }} }}
@keyframes sleep {{ from {{ opacity: .7; }} to {{ transform: translate(8px, -19px); opacity: 0; }} }}"""

    body = f'''
  <defs>
    <clipPath id="room"><rect width="880" height="448" rx="12"/></clipPath>
    <clipPath id="window">
      <path d="M40 56h92v72H40z M140 56h92v72h-92z M40 136h92v72H40z M140 136h92v72h-92z"/>
    </clipPath>
    <clipPath id="screen"><rect x="336" y="120" width="224" height="128"/></clipPath>
    <pattern id="wall" width="64" height="448" patternUnits="userSpaceOnUse">
      <rect width="64" height="448" fill="var(--wall)"/>
      <rect x="32" width="32" height="360" fill="var(--stripe)"/>
    </pattern>
  </defs>
  <g clip-path="url(#room)" shape-rendering="crispEdges">
    <rect width="880" height="360" fill="url(#wall)"/>
    <rect y="360" width="880" height="88" fill="var(--plank)"/>
    <path d="M0 352h880v8H0z" fill="var(--wood)"/>
    <path d="M0 380h352v4H0z M360 380h176v4H360z M544 380h336v4H544z
             M0 404h152v4H0z M160 404h176v4H160z M344 404h176v4H344z M528 404h176v4H528z M712 404h168v4H712z
             M0 428h72v4H0z M80 428h208v4H80z M296 428h208v4H296z M512 428h176v4H512z M696 428h176v4H696z"
          fill="var(--seam)"/>

    <rect x="32" y="48" width="208" height="168" fill="#10151e"/>
    <g clip-path="url(#window)">
      <rect x="40" y="56" width="192" height="152" fill="var(--glass)"/>
      <path class="clouds animated" d="M21 116h7v-8h8v-5h10v5h10v8h11v12H21z
              M74 152h7v-8h11v-6h12v6h14v8h10v12H74z
              M166 83h8v-7h11v-5h14v5h9v7h9v11h-51z" fill="#e7f0fa"/>
      <path class="rain animated" d="{falling_rain}" fill="#accaff"/>
    </g>
    <rect x="24" y="216" width="224" height="12" fill="var(--wood)"/>

    <rect x="224" y="40" width="412" height="52" fill="#10151e"/>
    <rect x="228" y="44" width="404" height="44" fill="#f4e8cf"/>
    {nameplate}

    <circle cx="768" cy="64" r="28" fill="#0f141d" shape-rendering="geometricPrecision"/>
    <circle cx="768" cy="64" r="24" fill="#f4e8cf" shape-rendering="geometricPrecision"/>
    <path d="M757 57l11 7 8-20" stroke="#322a20" stroke-width="3"
          fill="none" shape-rendering="geometricPrecision"/>

    <path class="lamp animated" d="M248 264h120l-44-108h-42z" fill="#f2d27a" opacity=".09"/>
    <path d="M296 153h8v103h-8z M282 252h40v12h-40z" fill="#424650"/>
    <rect x="280" y="136" width="48" height="20" fill="#f6d364"/>

    <rect x="328" y="112" width="240" height="144" fill="#3b4352"/>
    <rect x="336" y="120" width="224" height="128" fill="#0d1728"/>
    <g clip-path="url(#screen)">
      <g class="feed animated mono" font-size="10" shape-rendering="auto">
{feed}
      </g>
    </g>
    <path d="M388 252h120v12H388z M384 264h96v4h-96z" fill="#525964"/>

    <path d="M552 232h24v8h8v12h-8v12h-24z" fill="#f0e4ce"/>
    <path d="M576 244h4v4h-4z" fill="var(--wall)"/>
    <path class="steam animated" d="M556 213h4v14h-4z M564 216h4v12h-4z M572 218h4v10h-4z" fill="#b8c6d5"/>
    <path d="M264 264h368v16H264z" fill="var(--wood)"/>
    <path d="M264 280h368v8H264z M280 288h12v64h-12z M604 288h12v64h-12z" fill="#513725"/>
    <path d="M496 240h12v56h-12z M440 296h72v12h-72z M468 308h12v52h-12z" fill="#303942"/>

    <path d="M680 176h176v12H680z M680 248h176v12H680z" fill="var(--wood)"/>
    <path d="M680 184h176v4H680z M680 256h176v4H680z" fill="#523a29"/>
{bookshelf}

    <path class="leaves animated" d="M164 248h8v64h-8z M144 264h24v12h-24z M172 256h28v12h-28z
             M136 284h32v12h-32z M176 280h24v12h-24z" fill="#32a347"/>
    <path d="M140 312h56v8h-4v40h-48v-40h-4z" fill="#905a3b"/>
    <path d="M140 312h56v8h-56z" fill="#a26b48"/>

    <g class="cat animated">
      <path class="tail animated" d="M680 344h28v8h-28z" fill="#c37c38"/>
      <path d="M704 336h48v-16h8v5h8v-5h8v24h-8v16h-64z" fill="#e7a354"/>
      <path d="M710 344h42v4h-42z" fill="#bd793d"/>
      <path d="M752 324h8v4h-8z M768 324h8v4h-8z" fill="#b47438"/>
    </g>
    <g class="sleep animated">
      {pixel_text("Z", 785, 285, 3, "#9aabc1")}
    </g>
  </g>'''
    return svg(880, 448, f"{profile['name']}'s pixel studio",
               "A rainy pixel-art room with a scrolling public GitHub commit log, language books, and a sleeping cat.",
               body, style)


def studio_about(profile):
    bio = "\n".join(
        f'  <text x="36" y="{141 + index * 23}" class="sans" font-size="17" fill="var(--text)">{escape(line)}</text>'
        for index, line in enumerate(wrap(profile["bio"], 58))
    )
    metadata = (
        f"{profile['location']} · {profile['followers']} followers · "
        f"{profile['repository_count']} repositories · ★ {profile['stars']} stars"
    )
    body = f'''
  {panel(880, 230)}
  {pixel_text("> ABOUT", 36, 40, 2, "var(--accent)")}
  <text x="36" y="104" class="sans" font-size="29" font-weight="800" fill="var(--text)">{escape(profile["name"])}</text>
{bio}
  <text x="36" y="191" class="mono" font-size="13" fill="var(--muted)">{escape(metadata)}</text>
  <rect x="725" y="58" width="126" height="126" fill="none" stroke="var(--text)" stroke-width="2"/>
  <rect x="729" y="62" width="118" height="118" fill="var(--border)"/>
  <image x="732" y="65" width="112" height="112" style="image-rendering:pixelated" href="{escape(profile["avatar"], quote=True)}"/>
'''
    return svg(880, 230, f"About {profile['name']}", f"{profile['bio']} {metadata}", body)


def pixel_hud(profile):
    stats = [
        (abbreviated(profile["commit_count"]), "COMMITS"),
        (str(profile["pull_requests"]), "PULL REQS"),
        (str(profile["stars"]), "STARS"),
        (f"{profile['contributions']['best_streak']}D", "BEST STREAK"),
    ]
    items = [panel(880, 84)]
    for x, (value, label) in zip([28, 242, 456, 670], stats):
        items.append(pixel_text(value, x, 18, 4, "var(--text)"))
        items.append(pixel_text(label, x, 56, 2, "var(--muted)"))
    description = (
        f"{profile['commit_count']:,} public commits, {profile['pull_requests']} public pull requests, "
        f"{profile['stars']} stars, and a {profile['contributions']['best_streak']}-day best streak."
    )
    return svg(880, 84, "GitHub stats", description, "\n  ".join(items))


def pixel_header():
    body = f'''
  {pixel_text("> PROJECTS", 0, 14, 3, "var(--accent)")}
  <path d="M195 24H880" fill="none" stroke="var(--border)" stroke-dasharray="6 6"/>
'''
    return svg(880, 44, "Projects", "Pinned GitHub projects", body)


def pixel_card(project):
    language = project["language"]
    if language == "HTML":
        block, accent, highlight = "#642510", "#d8502b", "#f97247"
        icon = '<path d="M0 0h14l-1.3 14-5.7 1.5L1.3 14z" fill="#e44d26"/><path d="M3.5 3h7l-.2 2H5.8l.1 1.3h4.3l-.5 4.9-2.7.8-2.6-.8-.2-2h1.7l.1.7 1.1.3 1.2-.3.2-1.8H4z" fill="#f9e3d8"/>'
    else:
        block, accent, highlight = "#17395c", "#2c71b6", "#469cde"
        icon = '<rect width="16" height="16" fill="#3178c6"/><text x="8" y="13" class="mono" font-size="10" font-weight="bold" fill="#101721" text-anchor="middle">TS</text>'
    seed = sha256(project["name"].encode()).digest()
    tiles = []
    for row in range(7):
        for column in range(4):
            shade = seed[row * 4 + column] % 4
            if shade < 2:
                continue
            fill = accent if shade == 2 else highlight
            columns = [column] if column == 3 else [column, 6 - column]
            for position in columns:
                tiles.append(f'<rect x="{22 + position * 12}" y="{40 + row * 12}" width="12" height="12" fill="{fill}"/>')
    name = project["name"]
    heading = name if len(name) < 24 else name[:23] + "…"
    language_x = 359 if language == "HTML" else 315
    body = f'''
  {panel(430, 168)}
  <rect x="14" y="34" width="100" height="100" rx="8" fill="{block}"/>
  <g class="sprite animated" shape-rendering="crispEdges">
    {"".join(tiles)}
  </g>
  <text x="132" y="45" class="mono" font-size="14" font-weight="bold" fill="var(--text)">{escape(heading)}</text>
  <text x="132" y="71" class="sans" font-size="13" fill="var(--muted)">{escape(project["description"])}</text>
  <path d="M137 138v4h5v3h-3v5h-2v-3h-3v3h-2v-5h-2v-3h5v-4z" fill="var(--accent)"/>
  {pixel_text(str(project["stars"]), 156, 138, 2, "var(--accent)")}
  <g transform="translate({language_x} 137)">
    {icon}
    <text x="23" y="13" class="mono" font-size="12" fill="var(--muted)">{escape(language)}</text>
  </g>'''
    style = """.sprite { animation: bob 3.4s steps(3, end) infinite alternate; }
@keyframes bob { from { transform: translateY(3px); } to { transform: translateY(-3px); } }"""
    return svg(430, 168, name, f"{project['description']}. {language}. {project['stars']} stars.", body, style)


def studio_log(activity):
    start = date.fromisoformat(activity["start"])
    weeks = (len(activity["levels"]) + 6) // 7
    first_week = max(0, weeks - 26)
    calendar = []
    for week in range(first_week, weeks):
        column = week - first_week
        levels = activity["levels"][week * 7:(week + 1) * 7]
        squares = []
        for day, level in enumerate(levels):
            fill = "var(--empty)" if level == "0" else f"var(--level{level})"
            day_label = (start + timedelta(weeks=week, days=day)).isoformat()
            squares.append(f'<rect x="{36 + column * 16}" y="{86 + day * 16}" width="13" height="13" fill="{fill}"><title>{day_label}</title></rect>')
        calendar.append(f'  <g class="week animated" style="animation-delay:{column * 36}ms">{"".join(squares)}</g>')
    cells = "\n".join(calendar)

    values = [
        ("CURRENT STREAK", f"{activity['current_streak']} " + ("day" if activity["current_streak"] == 1 else "days")),
        ("BEST STREAK", f"{activity['best_streak']} days"),
        ("PAST YEAR", f"{activity['year_total']:,}"),
    ]
    labels = []
    for index, (label, value) in enumerate(values):
        y = 92 + index * 56
        labels.append(f'''  <text x="520" y="{y}" class="mono" font-size="12" letter-spacing=".5" fill="var(--muted)">{label}</text>
  <text x="520" y="{y + 26}" class="sans" font-size="23" font-weight="800" fill="var(--text)">{value}</text>''')
    metrics = "\n".join(labels)
    body = f'''
  {panel(880, 264)}
  {pixel_text("> ACTIVITY", 36, 40, 2, "var(--accent)")}
{cells}
{metrics}
'''
    style = """.week { animation: reveal .45s ease-out both; }
@keyframes reveal { from { opacity: 0; } to { opacity: 1; } }"""
    return svg(880, 264, "GitHub activity", f"Public contribution calendar for the last 26 weeks through {activity['through']}. "
               f"Current streak {activity['current_streak']} days. Best streak {activity['best_streak']} days. "
               f"{activity['year_total']:,} contributions in the past year.",
               body, style)


def main():
    profile = json.loads((ASSETS / "profile.json").read_text(encoding="utf-8"))
    images = {
        "pixel-room.svg": pixel_room(profile),
        "studio-about.svg": studio_about(profile),
        "pixel-hud.svg": pixel_hud(profile),
        "pixel-header.svg": pixel_header(),
        "pixel-card-resiscolor.svg": pixel_card(profile["projects"][0]),
        "pixel-card-beasiswa.svg": pixel_card(profile["projects"][1]),
        "studio-log.svg": studio_log(profile["contributions"]),
    }
    for filename, image in images.items():
        (ASSETS / filename).write_text(image, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
