"""Brand v7 for every desk page (Andrew, 14 Dec 2026, Gatekeeper 1D): the same look as the home site
(afritechsports.github.io, brand rules of 3 Dec 2026). One main colour, Afritech logo navy #041448, one accent,
Afritech blue #006CD2, Montserrat only. Applied last to every built page, so the shared top bar, the U-17 desk,
the nation pages, the stats pages, the commission page and the Juniori desk all match.

Kept for meaning: chart series colours, the red loss and error state, the amber "to fill" markers and the colours
inside images. The Intercontinental Cup desk and the tournament app were already on this brand (8 Dec 2026)."""
import re

# 29 Nov 2026 palette -> 3 Dec 2026 palette
HEX = {
    "1B2C55": "041448",  # navy (main colour)
    "0E1B3F": "041448",  # deep navy: dark areas use logo navy
    "0A1638": "041448",  # footer navy
    "13254F": "182757",  # card on navy (white at about 8% over #041448)
    "1A2A45": "1D2C5A",  # soft surface on navy (about 10%)
    "16253F": "13224F",  # ring on navy (about 6%)
    "2A3D5A": "34407A",  # line on navy
    "16843D": "006CD2",  # accent
    "106A30": "0059AD",  # accent as text on light tints
    "7FD39B": "7DB8F2",  # accent as text on navy
    "EAF4EE": "E6F0FA",  # accent band
    "1B2A41": "041448",  # body ink
}
RGB = {
    "27,44,85": "4,20,72",
    "14,27,63": "4,20,72",
    "22,132,61": "0,108,210",
    "16,106,48": "0,89,173",
    "127,211,155": "125,184,242",
    "124,242,154": "125,184,242",
}
_hex = re.compile(r"#(" + "|".join(HEX) + r")\b", re.I)
_rgb = re.compile(r"rgba?\(\s*(" + "|".join(k.replace(",", r"\s*,\s*") for k in RGB) + r")\s*([,)])")
_fam = re.compile(r"""(["'])(Barlow Condensed|Source Sans 3|IBM Plex Mono|Arial Narrow)\1""")
_attr = re.compile(r"""(font-family=["'])(Barlow Condensed|Source Sans 3|IBM Plex Mono)""")
_face = re.compile(r"@font-face\{[^}]*font-family:\s*(['\"])(Barlow Condensed|Source Sans 3|IBM Plex Mono)\1[^}]*\}")

# Heading scale and weight from the home site (v7): Montserrat 800, sentence case.
CSS = """<style id="afs-brand-v7">
html body,html body .afs-bar,html body .afs-bar *{font-family:'Montserrat',-apple-system,"Segoe UI",Roboto,sans-serif}
html body :is(h1,h2,h3){font-family:'Montserrat',-apple-system,"Segoe UI",Roboto,sans-serif;font-weight:800;letter-spacing:-.01em;text-transform:none}
html body h1{font-size:clamp(34px,5.6vw,64px);line-height:1.08}
html body h2{font-size:clamp(26px,3.6vw,42px);line-height:1.12}
html body h3{font-size:clamp(19px,2vw,23px);line-height:1.25}
html body :is(.kpi,.k,.tile,.stat,.kn) b{font-variant-numeric:tabular-nums;letter-spacing:-.01em}
/* Montserrat runs wider than the old condensed titles: let the radars page menu scroll inside itself and keep
   long uppercase labels (Kiswahili "Kinachomshusha") inside their boxes */
.bar .brand{margin-right:14px}
.bar nav a{text-transform:none;font-size:.95rem;letter-spacing:0;padding:8px 9px}
@media (min-width:641px){.bar nav{flex-wrap:wrap;justify-content:flex-end;min-width:0}}
@media (min-width:641px) and (max-width:1199px){.bar .wrap{flex-wrap:wrap;padding-bottom:6px}.bar nav{order:3;width:100%;margin-left:0;justify-content:flex-start}}
@media (max-width:640px){.bar nav{min-width:0}}
.ladder2>*{min-width:0}.ladder2 b{letter-spacing:.02em;overflow-wrap:break-word}
.rc,.nat{min-width:0}.rc>*,.nat>*{min-width:0;overflow-wrap:break-word}
a.t>*{min-width:0;overflow-wrap:break-word}
.nat header{flex-wrap:wrap;row-gap:2px}
@media (max-width:400px){.afs-mob a,.afs-mob summary{padding:10px 6px;font-size:14px}.afs-brand{font-size:15px}}
/* One navy now, so surfaces that sat a shade lighter on the old deep navy get a soft white layer or an outline */
.afs-bar a:hover,.afs-bar summary:hover{background:rgba(255,255,255,.10)}
.btn.ghost{background:transparent;border:2px solid rgba(255,255,255,.75)}
@media (min-width:1200px){.bar nav a{padding:8px 6px;font-size:.88rem}.bar .brand{margin-right:8px}
.bar .wrap:has(nav > :nth-child(10)){flex-wrap:wrap;padding-bottom:6px}.bar nav:has(> :nth-child(10)){order:3;width:100%;margin-left:0;justify-content:flex-start}}
/* AA contrast in dark mode (14 Dec 2026): these kept light-mode colours on navy before the re-skin */
.mast h1 em{color:#7DB8F2!important}
.chips button[aria-pressed="true"]{color:var(--bg)!important}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .res.L{color:#FCA5A5!important}
:root:not([data-theme="light"]) .st .gd-p{color:#7DB8F2}:root:not([data-theme="light"]) .st .gd-n{color:#FCA5A5}
:root:not([data-theme="light"]) .st thead th{background:#1D2C5A}}
@media (prefers-color-scheme:light){:root:not([data-theme="dark"]) .res.W{color:#004A91}:root:not([data-theme="dark"]) .res.L{color:#991B1B!important}}
[data-theme="light"] .res.W{color:#004A91}[data-theme="light"] .res.L{color:#991B1B!important}
[data-theme="dark"] .res.L{color:#FCA5A5!important}[data-theme="dark"] .st .gd-p{color:#7DB8F2}[data-theme="dark"] .st .gd-n{color:#FCA5A5}[data-theme="dark"] .st thead th{background:#1D2C5A}
</style>"""


def _rgb_sub(m):
    key = re.sub(r"\s+", "", m.group(1))
    return m.group(0).replace(m.group(1), RGB[key], 1)


def apply(html, montserrat):
    """Recolour and re-type one built page. `montserrat` is the @font-face CSS for Montserrat 400-800."""
    html = _face.sub("", html)
    html = _hex.sub(lambda m: "#" + HEX[m.group(1).upper()], html)
    html = _rgb.sub(_rgb_sub, html)
    html = _fam.sub("'Montserrat'", html)
    html = _attr.sub(r"\1Montserrat", html)
    if "font-family:'Montserrat';font-style:normal;font-weight:800" not in html:
        html = html.replace("<style", "<style>" + montserrat + "</style><style", 1)
    html = html.replace("</head>", CSS + "</head>", 1)
    return html
