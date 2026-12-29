"""Drawings of the landing page, as inline SVG. The buoys follow the official catalogue (questions See 182 to 200)."""
import math

RED, GREEN, YELLOW, BLACK, WHITE = "#d9101e", "#12833c", "#ffd100", "var(--pitch)", "#fff"


def _top(kind):
    cone = lambda y, up: f'<path d="M60 {y - 15}l13 24h-26z" fill="{BLACK}"/>' if up else f'<path d="M60 {y + 9}l13-24h-26z" fill="{BLACK}"/>'
    return {
        "can": f'<path d="M46 13h28v27H46z" fill="{RED}"/><path d="M64 13h10v27H64z" fill="#000" opacity=".2"/>',
        "cone": f'<path d="M60 8l17 32H43z" fill="{GREEN}"/><path d="M60 8l17 32H65z" fill="#000" opacity=".2"/>',
        "ball": f'<circle cx="60" cy="26" r="14" fill="{RED}"/><path d="M60 12a14 14 0 0 1 0 28 22 22 0 0 0 0-28z" fill="#000" opacity=".2"/>',
        "north": cone(16, True) + cone(43, True),
        "cross": f'<path d="M47 13l26 26M73 13L47 39" stroke="{YELLOW}" stroke-width="8"/>',
    }[kind]


# kind: (topmark, colours from top to bottom, vertical stripes?, colour of the light, its rhythm in the style sheet)
BUOYS = {
    "port": ("can", [RED], False, "#ff3b30", "flash"),
    "starboard": ("cone", [GREEN], False, "#2fe07a", "flash late"),
    "middle": ("ball", [RED, WHITE, RED, WHITE, RED], True, "#fff", "iso"),
    "north": ("north", [BLACK, YELLOW], False, "#fff", "quick"),
    "special": ("cross", [YELLOW], False, "#ffd84a", "flash slow"),
}


def buoy(kind):
    top, colours, upright, light, rhythm = BUOYS[kind]
    body = "M50 68h20l5 74h22q11 0 11 12v22q0 12-12 12H24q-12 0-12-12v-22q0-12 11-12h22z"
    clip = f"b-{kind}"
    if upright:
        step = 96 / len(colours)
        fill = "".join(f'<path d="M{12 + i * step:.1f} 60h{step + .5:.1f}v130h-{step + .5:.1f}z" fill="{c}"/>' for i, c in enumerate(colours))
    else:
        step = 122 / len(colours)
        fill = "".join(f'<path d="M0 {66 + i * step:.1f}h120v{step + 1:.1f}H0z" fill="{c}"/>' for i, c in enumerate(colours))
    return (f'<svg viewBox="0 0 120 200" aria-hidden="true"><defs><clipPath id="{clip}"><path d="{body}"/></clipPath></defs>'
            f'<path d="M60 36v32" stroke="{BLACK}" stroke-width="4"/>{_top(top)}'
            f'<circle class="glow {rhythm}" cx="60" cy="62" r="26" fill="{light}"/>'
            f'<path d="M53 56h14v13H53z" fill="{light}" stroke="{BLACK}" stroke-width="3"/>'
            f'<g clip-path="url(#{clip})">{fill}<path d="M62 60h60v130H76z" fill="#000" opacity=".16"/>'
            f'<path d="M50 90l22 24M71 90l-24 24M47 116l28 26M74 116l-30 26" stroke="#fff" stroke-opacity=".35" stroke-width="2.5"/>'
            '<path d="M0 142h120" stroke="#000" stroke-opacity=".3" stroke-width="3"/></g></svg>')


def coast():
    """The far shore, a lighthouse and a sailing boat, standing on the horizon."""
    bands = "".join(f'<path d="M{118 - w} {y}h{2 * w}l2.6 44h-{2 * w + 5.2:.1f}z" fill="{RED if i % 2 == 0 else WHITE}"/>'
                    for i, (y, w) in enumerate((92 + 44 * k, 17 + 2.6 * k) for k in range(5)))
    return f'''<svg class="coast" viewBox="0 0 900 340" aria-hidden="true">
<path class="far" d="M0 340v-24q90-26 210-20t210-16q130-26 250-6t230-6v72z"/>
<path class="near" d="M96 340q56-32 130-34 90-4 150 14 60 16 130 20z"/>
<g transform="translate(130)"><path class="beam" d="M118 74l1300-130v290z"/>
{bands}<path d="M123 93h12l13 219h-20z" fill="#000" opacity=".16"/>
<path d="M94 84h48v9H94z" fill="{BLACK}"/><path class="lamp" d="M104 60h28v24h-28z"/><path d="M100 60q18-26 36 0z" fill="{RED}"/></g>
<g class="yacht"><path d="M640 50v236" stroke="#5d4a33" stroke-width="5"/>
<path class="sail" d="M632 62q-74 92-92 214 48 8 92-2z"/><path class="sail two" d="M649 44q84 104 112 226-56 14-112 6z"/>
<path d="M649 44q84 104 112 226-26 7-54 9Q700 150 649 44z" fill="#000" opacity=".08"/>
<path d="M516 290q130 14 268-6-22 50-52 56H566q-34-16-50-50z" fill="#8f1d22"/><path d="M516 290q130 14 268-6l-4 11q-130 18-258 6z" fill="{WHITE}"/></g>
</svg>'''


def signal(pattern):
    """Short blasts as dots, prolonged blasts as bars, as in the catalogue."""
    x, parts = 0, []
    for mark in pattern:
        width = 40 if mark == "-" else 16
        parts.append(f'<rect x="{x}" width="{width}" height="16" rx="{8 if mark == "." else 2}"/>')
        x += width + 12
    return f'<svg viewBox="0 0 {x - 12} 16" width="{x - 12}" height="16" aria-hidden="true">{"".join(parts)}</svg>'


def chart(course, start, end, label):
    """Navigation task 1: the course line, drawn at its true angle."""
    ax, ay, length = 70, 214, 400
    bx, by = ax + length * math.sin(math.radians(course)), ay - length * math.cos(math.radians(course))
    rose = "".join(
        f'<path d="M0-{58 if d % 30 else 50}V-64" transform="rotate({d})"/>' for d in range(0, 360, 10))
    grid = "".join(f'<path d="M{x} 0v300"/>' for x in range(30, 560, 105)) + "".join(f'<path d="M0 {y}h560"/>' for y in range(45, 300, 105))
    ticks = "".join(f'<path d="M0-6v12" transform="translate({ax + (bx - ax) * i / 6.1:.1f} {ay + (by - ay) * i / 6.1:.1f}) rotate({course - 90})"/>' for i in range(1, 7))
    return f'''<svg class="chart" viewBox="0 0 560 300" role="img" aria-label="{label}">
<path class="deep" d="M0 0h560v300H0z"/><path class="shoal" d="M330 300q20-54 96-60t134-52v112zM0 0h200q-24 44-96 46T0 78z"/>
<g class="grid">{grid}</g>
<g class="rose" transform="translate(150 96)"><circle r="64"/>{rose}<path class="needle" d="M0-50L7 0 0 50-7 0z"/><path d="M-50 0h100"/><text y="-70">N</text></g>
<path class="course" d="M{ax} {ay}L{bx:.1f} {by:.1f}"/><g class="course">{ticks}</g>
<circle class="fix" cx="{ax}" cy="{ay}" r="8"/><circle class="fix" cx="{bx:.1f}" cy="{by:.1f}" r="8"/>
<text class="place" x="{ax - 24}" y="{ay + 30}">{start}</text><text class="place" x="{bx - 8:.1f}" y="{by - 18:.1f}">{end}</text>
<text class="value" x="268" y="{ay - 74}">rwK 079°</text></svg>'''
