"""A self-contained reading copy of the public panels, with no journal or scripts."""

from html import escape
from math import sin
import re


def _peaks(points, ink, height):
    """Layer short ink strokes down each ridge. Decoration uses no campaign draws."""
    path = []
    strokes = []
    for (start, low), (end, high) in zip(points, points[1:]):
        for x in range(start, end, 3):
            y = low + (high - low) * (x - start) / (end - start)
            y += height * (2 * sin(x * .14) + sin(x * .37) + sin(x * 1.37))
            path.append(f"{x},{int(y)}")
            if x % 4 == 0:
                length = int(height * (11 + 9 * sin(x * .2)))
                strokes.append(f"M{x} {int(y+4)}l{-length//2} {length}")
    return (f'<polygon points="{points[0][0]},220 {" ".join(path)} 904,220" fill="{ink}"/>'
            f'<path d="{"".join(strokes)}" fill="none" stroke="#edf1d9" stroke-opacity=".18"/>')


def _landscape():
    ridges = (
        ([(0, 155), (185, 83), (303, 122), (461, 34), (479, 36), (543, 99),
          (568, 84), (612, 116), (737, 61), (807, 85), (906, 12)], "#9fb4a6", 1.1),
        ([(0, 143), (165, 109), (238, 137), (341, 71), (360, 69), (446, 132),
          (496, 118), (600, 166), (750, 87), (788, 117), (906, 54)], "#5f8d82", 1.5),
        ([(0, 172), (193, 135), (262, 112), (366, 174), (422, 157), (517, 206),
          (639, 174), (735, 135), (765, 136), (906, 79)], "#295f59", 1),
    )
    layers = "".join(_peaks(*ridge) + '<rect width="910" height="220" fill="url(#mist)"/>'
                     for ridge in ridges)
    pines = "".join(f'<use href="#pine" transform="translate({x} {y}) scale({k})"/>'
                    for x, y, k in ((796, 178, .68), (828, 167, 1.04), (849, 158, .78),
                                     (878, 149, 1.4), (909, 143, 1.1), (766, 197, .45)))
    return f"""<svg aria-hidden="true" viewBox="0 0 900 220" preserveAspectRatio="xMaxYMid slice">
<defs>
 <linearGradient id="mist" x1="0" x2="0" y1="0" y2="1">
 <stop offset=".42" stop-color="#e7e9cf" stop-opacity="0"/>
 <stop offset=".96" stop-color="#e2e8d6" stop-opacity=".93"/></linearGradient>
 <g id="pine" fill="#163f3d">
 <path d="M-2 1L0-79 2 2M0-91L-9-69 -3-71 -15-56 -7-59 -22-44 -8-48 -25-31 -12-33 -28-19 -4-25 17-21 9-27 25-24 11-39 18-38 7-55 14-52 4-72 9-68Z"/>
 </g>
</defs>
<circle cx="633" cy="78" r="50" fill="#c26347"/>
{layers}
<path d="M466 83l72-3 154 3-138 3z M571 99l92-2 82 1-96 2z M363 146l190-3 116 4z"
 fill="#e8ead6" opacity=".7"/>
<path d="M531 51q12-3 17 6 2-9 14-13-9 5-13 16z M568 35q8 1 11 6 2-8 12-9-8 3-11 12z
 M522 72q6-1 11 4 2-6 9-8-6 3-9 10z" fill="#183f3d"/>
<path d="M631 220l53-15 22-3 80-26 37-15 77-27v86z" fill="#163f3d"/>
{pines}
</svg>"""


_STYLE = """
*{box-sizing:border-box}
:root{--paper:#f5f2e8;--card:#fffdf6;--ink:#142f30;--soft:#566961;--line:#d9dbcc;
 --accent:#99402b;--jade:#166356;--pale:#e3ebe0;--edge:#b8c6b7;--night:#142f30}
#night:checked~.paper{--paper:#102828;--card:#173433;--ink:#faf0d6;--soft:#b0c6ba;
 --line:#37524c;--accent:#ffad83;--jade:#94d6b7;--pale:#294c44;--edge:#455f58}
body{margin:0}.paper{min-height:100vh;color:var(--ink);background:var(--paper);font:16px/1.45 system-ui,sans-serif;
 font-variant-numeric:tabular-nums}
main,header,.mast{width:min(1080px,92%);margin:auto}
header,.left,.controls,footer{display:flex;align-items:center;justify-content:space-between;gap:14px}
header{padding:19px 0} .left{gap:12px;font:italic 23px Georgia,serif}
.seal{width:32px;height:34px;border-radius:7px 3px 6px 4px;background:#a54630;
 display:grid;place-items:center;transform:rotate(-4deg)}
.controls{font:600 12px system-ui;gap:8px;padding:8px 14px;border:1px solid var(--edge);border-radius:28px}
h1,h2,h3,p,dl{margin:0} label,summary{cursor:pointer}
.mast{border:1px solid var(--edge);border-radius:5px;position:relative;overflow:hidden;
 isolation:isolate;min-height:208px;display:flex;align-items:center;background:#e9e6cb}
.mast>svg{position:absolute;inset:0 0 0 auto;width:90%;height:100%;z-index:-2}
.mast:before{content:"";inset:0;position:absolute;
 background:linear-gradient(90deg,#ede9d6 14%,#ede9d6ed 33%,#ede9d600 62%);z-index:-1}
.identity{padding:28px 4%;width:54%;color:#173c39;overflow-wrap:anywhere}
.overline,.small{font:700 11px/1.45 system-ui;letter-spacing:2px;text-transform:uppercase}
.overline{color:#8f3925}
h1{font:normal clamp(38px,5vw,58px)/1.16 Georgia,serif;letter-spacing:-1px;margin:8px 0 15px}
.where{font:600 14px/1.55 system-ui}.where span{color:#984831;padding-right:10px}
main{display:grid;grid-template-columns:232px minmax(0,1fr);gap:44px;padding:34px 0 60px}
nav{display:flex;flex-direction:column;gap:3px}
nav label{padding:10px 13px;border-radius:4px;color:var(--soft);font-size:14px;display:flex;
 gap:12px;align-items:center;min-height:43px}
nav label:hover,summary:hover{background:var(--pale)}
nav b{font:italic 15px Georgia,serif;color:var(--accent)}
.hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
article{min-width:0;overflow-wrap:anywhere}section{display:none}
.small{color:var(--accent)}
h2{font:normal 34px/1.18 Georgia,serif;margin:6px 0 20px}
details{background:var(--card);border:1px solid var(--line);border-radius:6px;margin-bottom:16px}
summary{padding:16px 22px;list-style:none;display:flex;gap:10px;align-items:center;
 font:normal 22px Georgia,serif;color:var(--jade)}
summary::-webkit-details-marker{display:none}
summary:before{content:"◆";font:14px Georgia;color:var(--accent)}
summary:after{content:"+";margin-left:auto;font:20px system-ui}
details[open]>summary:after{content:"−"}
dl{padding:0 23px 10px}
dl>div{display:grid;grid-template-columns:30% minmax(0,1fr);border-top:1px solid var(--line);
 align-items:baseline;padding:13px 0;gap:16px}
dt{color:var(--soft);font-size:14px}
dd{margin:0;font-size:16px;line-height:1.55}
dd:only-child{grid-column:1/-1}
.track{display:inline-flex;gap:3px;flex:1;max-width:260px}
.bar{display:flex;gap:14px;align-items:center;color:var(--jade);font-weight:600}
i{flex:1;display:block;height:10px;background:var(--pale);transform:skew(-13deg)}
.full{background:var(--jade)}
footer{font-size:13px;color:var(--soft);margin:22px 0}
a{color:var(--jade)}
summary:focus-visible,a:focus-visible,#night:focus-visible~.paper .controls{
 outline:3px solid var(--accent);outline-offset:2px}
.controls:before{content:"☾";font-size:15px;line-height:1}
#night:checked~.paper .controls:before{content:"☀"}
#night:checked~.paper .controls{color:var(--accent)}
@media(max-width:760px){
 main{display:block;padding-top:12px}
 nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px;
 max-height:146px;overflow:auto;border-bottom:1px solid var(--line);padding-bottom:9px;margin-bottom:22px}
 nav label{padding:8px;gap:8px;font-size:13px;line-height:1.3}
 .mast{min-height:164px}.mast>svg{width:100%}
 .mast:before{background:linear-gradient(90deg,#ede9d6 10%,#ede9d6e8 41%,transparent 83%)}
 .identity{width:68%;padding:21px 16px}
 header{padding:14px 0}
 h1{font-size:36px}.overline{font-size:10px}.where{font-size:12px}
 .left{font-size:21px}.controls{font-size:11px;padding:8px 12px}
 h2{font-size:29px}summary{font-size:20px;padding:14px}
 dl{padding:0 14px 6px}dl>div{grid-template-columns:29% minmax(0,1fr);gap:9px;padding:11px 0}
 dt{font-size:13px}dd{font-size:15px}.track{gap:2px}i{height:8px}
}
@media print{nav,header,.mast>svg,footer{display:none}main{display:block}section{display:block}
details{break-inside:avoid}}
"""


def _value(text):
    match = re.fullmatch(r"([▰▱]+) +([0-9/ .of]+)", text)
    if not match:
        return escape(text)
    strokes = "".join('<i class="full"></i>' if ch == "▰" else "<i></i>" for ch in match[1])
    return (f'<span class="bar"><span class="track" aria-hidden="true">{strokes}</span>'
            f'{escape(match[2])}</span>')


def _section(section):
    rows = []
    for name, content in section.rows:
        key = f"<dt>{escape(name)}</dt>" if name else ""
        rows.append(f"<div>{key}<dd>{_value(content)}</dd></div>")
    return (f"<details open><summary>{escape(section.title)}</summary>"
            f'<dl>{"".join(rows)}</dl></details>')


def render(book):
    """Only public strings cross this boundary. Native controls also work offline."""
    record = book["character"]
    name = next((v for k, v in record.sections[0].rows if k == "Name"), "Unassessed")
    name = "Traveller" if name == "Unassessed" else name
    radios, buttons, chapters, rules = [], [], [], []
    for i, panel in enumerate(book.values(), start=1):
        title = escape(panel.title)
        state = " checked" if i == 1 else ""
        radios.append(f'<input class="hidden" type="radio" name="view" id="v{i}"{state}>')
        buttons.append(f'<label for="v{i}"><b>{i:02}</b>{title}</label>')
        rules.append(f'#v{i}:checked~article #part{i}{{display:block}}'
                     f'#v{i}:checked~nav [for="v{i}"]{{color:var(--ink);background:var(--pale);'
                     f'box-shadow:inset 3px 0 var(--jade);font-weight:650}}'
                     f'#v{i}:focus-visible~nav [for="v{i}"]{{outline:3px solid var(--accent)}}')
        details = "".join(_section(row) for row in panel.sections)
        chapters.append(f'<section id="part{i}"><p class="small">Chapter {i:02} / {len(book):02}</p>'
                        f'<h2>{title}</h2>{details}</section>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{escape(name)} · Living Wuxia</title><style>{_STYLE}{"".join(rules)}</style></head>
<body id="top"><input class="hidden" type="checkbox" id="night"><div class="paper"><header><div class="left">
<span class="seal"><svg aria-hidden="true" viewBox="0 0 32 32" width="30" height="30">
<path d="M6 22V10M5 22H26L24 9M14 25L15 5M9 18L20 11 26 19" fill="none"
 stroke="#fff1ce" stroke-linejoin="round" stroke-width="2.1"/></svg></span>Living Wuxia</div>
<label class="controls" for="night">Night mode</label></header>
<div class="mast">{_landscape()}<div class="identity"><p class="overline">Cultivator record</p>
<h1>{escape(name)}</h1><p class="where"><span>{escape(record.clock)}</span>
{escape(record.location)}</p></div></div>
<main>{"".join(radios)}<nav aria-label="Chapters">{"".join(buttons)}</nav>
<article>{"".join(chapters)}<footer><span>Reading copy · Offline</span><a href="#top">Back to top ↑</a></footer>
</article></main></div></body></html>"""
