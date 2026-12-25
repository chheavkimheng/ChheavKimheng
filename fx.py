"""Extra animation layered onto every profile image."""
import re

def fx(svg):
    box = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not box or 'id="fxg"' in svg:
        return svg
    w, h = float(box[1]), float(box[2])
    n = [0]
    def anim(attr, values, dur):
        n[0] += 1
        return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" begin="{n[0] % 12 * 0.25}s" repeatCount="indefinite"/>'
    # skill tags and timeline stops pulse in a wave
    svg = re.sub(r'<rect([^>]*height="30" rx="15"[^>]*)/>', lambda m: f'<rect{m[1]}>{anim("stroke-width", "1.5;4.5;1.5", 3)}</rect>', svg)
    svg = re.sub(r'<circle([^>]* r="(10|5)"[^>]*)/>', lambda m: f'<circle{m[1]}>{anim("r", f"{m[2]};{int(m[2]) + 4};{m[2]}", 2)}</circle>', svg)
    out = ('<defs><linearGradient id="fxg" x1="0" x2="1"><stop stop-color="#5be7ff"/><stop offset=".5" stop-color="#ff8fc0"/><stop offset="1" stop-color="#ffc457"/></linearGradient></defs>')
    # light running down the coloured card stripes
    for x, y, height in re.findall(r'<rect x="(\d+)" y="(\d+)" width="8" height="(\d+)"', svg):
        out += f'<circle cx="{int(x) + 4}" cy="{y}" r="4" fill="#fff">{anim("cy", f"{y};{int(y) + int(height)}", 3)}</circle>'
    # glowing comet circling the border
    for width, opacity in ((8, .25), (3, 1)):
        out += (f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="14" fill="none" stroke="url(#fxg)" stroke-width="{width}" '
                f'opacity="{opacity}" pathLength="100" stroke-dasharray="14 36" stroke-linecap="round"><animate attributeName="stroke-dashoffset" from="100" to="0" dur="7s" repeatCount="indefinite"/></rect>')
    if h > 100:
        for i in range(16):
            out += f'<circle cx="{(i * 137 + 60) % int(w)}" cy="{(i * 71 + 20) % int(h)}" r="1.8" fill="#fff" opacity="0">{anim("opacity", "0;.9;0", 2 + i % 4)}</circle>'
        out += (f'<path d="M0 0l-70 -24" stroke="url(#fxg)" stroke-width="3" stroke-linecap="round" opacity="0">'
                f'<animateTransform attributeName="transform" type="translate" values="{w * .3} 0;{w} {h * .7};{w} {h * .7}" keyTimes="0;.18;1" dur="8s" repeatCount="indefinite"/>'
                '<animate attributeName="opacity" values="1;0;0" keyTimes="0;.18;1" dur="8s" repeatCount="indefinite"/></path>')
    return svg.replace("</svg>", out + "</svg>")
