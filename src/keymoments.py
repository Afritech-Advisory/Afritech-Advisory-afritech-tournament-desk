"""Key moments on the desk (Afritech Sports key-moment layer, 12 Dec 2026).

Reads src/data/key-moments.json, written by the automatic pipeline of the pinned afritech_matchdata
package (requirements-keymoments.txt). Nothing here asks a person to place a player or tag a moment.

* Match reports get a "Key moments, drawn" strip: one card per moment with the drawn frame, the READ
  line, the facts and a button that plays the moment through the desk's own clip player.
* Each page with moments gets "Find the moment": chips for phase, player, team, opponents bypassed,
  cutback available and checked before receiving. Every word is page text, so the four-language build
  translates it; the chips filter cards already on the page.
* Scout cards get "Lines broken" and "Checked before receiving" chips only when the player has frames.
  No frames, no chip: a number is never shown as zero for lack of video.

Off until "enabled" is true in the data file (Andrew turns it on after merging and after the
U-17 desk's 14 Dec closing run and the Intercontinental Cup desk's 16 Dec run). Off, every page
builds exactly as before.
"""
import html as H
import json
import pathlib

DATA = "src/data/key-moments.json"
LABEL = "Estimated automatically from match video by Afritech Sports"


def load(root):
    p = root / DATA
    km = json.loads(p.read_text()) if p.exists() else {}
    km.setdefault("enabled", False)
    km.setdefault("moments", [])
    return km


def on(km):
    return bool(km.get("enabled")) and bool(km.get("moments"))


def for_match(km, mid):
    return [m for m in km["moments"] if m.get("match") == mid] if on(km) else []


def _card(m):
    facts = "".join(f'<span class="km-fact">{H.escape(f)}</span>' for f in m.get("facts", [])[:3])
    nb = m.get("opponents_bypassed")
    btn = ""
    if m.get("v") and m.get("s") is not None:
        btn = (f'<button class="km-play" type="button" data-v="{H.escape(m["v"])}" data-s="{m["s"]}" data-e="{m["e"]}" '
               f'data-mt="{H.escape(m.get("mt", ""))}" data-g="{H.escape(m.get("title", ""))}">&#9654; Watch the moment</button>')
    return (f'<article class="km-card" data-phase="{H.escape(m.get("phase") or "")}" data-team="{H.escape(m.get("team") or "")}" '
            f'data-player="{H.escape(m.get("player") or "")}" data-nb="{"" if nb is None else int(nb)}" '
            f'data-cut="{H.escape(m.get("cutback") or "")}" data-chk="{H.escape(m.get("checked_before_receiving") or "")}">'
            f'<img alt="" loading="lazy" src="{H.escape(m["still"])}">'
            f'<div class="km-body"><p class="km-meta">{H.escape(m.get("meta", ""))}</p><h4>{H.escape(m.get("title", ""))}</h4>'
            f'<p class="km-read">{H.escape(m["read"])}</p><div class="km-facts">{facts}</div>{btn}'
            f'<div class="km-player" hidden></div><p class="km-src">{LABEL}</p></div></article>')


def strip(km, mid):
    ms = for_match(km, mid)
    if not ms:
        return ""
    return f'<h3>Key moments, drawn</h3><div class="km-strip">{"".join(_card(m) for m in ms)}</div>'


def _chips(key, label, values, fmt=str):
    if not values:
        return ""
    b = "".join(f'<button class="chip" type="button" data-k="{key}" data-v="{H.escape(str(v))}" aria-pressed="false">{H.escape(fmt(v))}</button>' for v in values)
    return f'<div class="km-row"><span class="km-lab">{label}</span>{b}</div>'


def finder(km, mids):
    """"Find the moment" for a page: the chips filter every key-moment card on that page."""
    ms = [m for mid in mids for m in for_match(km, mid)]
    if not ms:
        return ""
    vals = lambda k: sorted({m[k] for m in ms if m.get(k)})
    nb = sorted({m["opponents_bypassed"] for m in ms if m.get("opponents_bypassed") is not None})
    steps = [n for n in (1, 3, 5, 7, 9) if nb and n <= max(nb)]
    rows = (_chips("phase", "Phase", vals("phase")) + _chips("team", "Team", vals("team")) + _chips("player", "Player", vals("player"))
            + _chips("nb", "Opponents bypassed", steps, lambda n: f"{n}+")
            + (_chips("cut", "Cutback available", ["yes"], lambda v: "Yes") if any(m.get("cutback") in ("available", "taken") for m in ms) else "")
            + (_chips("chk", "Checked before receiving", ["yes"], lambda v: "Yes") if any(m.get("checked_before_receiving") == "yes" for m in ms) else ""))
    return (f'<section class="s km-find" id="find-the-moment"><div class="s-head"><p class="eyebrow">Key moments</p><h2>Find the moment</h2>'
            f'<p>Pick a chip and only the key moments that match stay on the page; each one plays its clip in place.</p></div>{rows}'
            f'<p class="km-count" aria-live="polite"></p></section>')


def card_chips(km, pid):
    """Scout-card chips, only for a player with key frames. Nothing at all when there are none."""
    if not on(km):
        return ""
    mine = [m for m in km["moments"] if m.get("pid") == pid]
    if not mine:
        return ""
    out = []
    nbs = [m["opponents_bypassed"] for m in mine if m.get("opponents_bypassed") is not None]
    if nbs:
        out.append(f'<span class="km-chip">Lines broken: <b>{max(nbs)}</b> opponents bypassed (estimated automatically from video)</span>')
    seen = [m for m in mine if m.get("checked_before_receiving") in ("yes", "no")]
    if seen:
        yes = sum(1 for m in seen if m["checked_before_receiving"] == "yes")
        out.append(f'<span class="km-chip">Checked before receiving: <b>{yes}/{len(seen)}</b> seen</span>')
    return f'<div class="km-chips">{"".join(out)}</div>' if out else ""


CSS = """
.km-strip{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin:10px 0 16px}
.km-card{background:#E4EAF3;border-radius:14px;overflow:hidden}
.km-card[hidden]{display:none}
.km-card img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover;background:#EEF1F7}
.km-body{padding:12px 14px}
.km-meta{font-size:13px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:#0059AD;margin:0}
.km-body h4{margin:4px 0;font-size:17px}
.km-read{font-size:16px;line-height:1.5;margin:0 0 8px}
.km-facts{display:flex;flex-wrap:wrap;gap:6px}
.km-fact,.km-chip{background:#E6F0FA;color:#0059AD;font-size:13px;font-weight:800;border-radius:8px;padding:5px 8px}
.km-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.km-src{font-size:13px;color:#4A5A7A;margin:8px 0 0}
.km-play{font-weight:800;background:#006CD2;color:#fff;border:0;border-radius:10px;padding:10px 14px;margin-top:8px;cursor:pointer}
.km-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.km-lab{font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:#0059AD;min-width:150px}
.km-find button.chip{font-weight:700;font-size:15px;border:2px solid #006CD2;background:#EEF1F7;color:#0059AD;border-radius:999px;padding:9px 14px;min-height:40px;cursor:pointer}
.km-find button.chip[aria-pressed=true]{background:#006CD2;color:#fff}
.km-count{font-weight:700}
@media(max-width:600px){.km-lab{min-width:100%}.km-strip{grid-template-columns:1fr}}
"""

JS = """<script>
(function(){
var f=document.getElementById('find-the-moment'),st={};
function draw(){var n=0;document.querySelectorAll('.km-card').forEach(function(c){var d=c.dataset,ok=true;
 if(st.phase&&d.phase!==st.phase)ok=false;if(st.team&&d.team!==st.team)ok=false;if(st.player&&d.player!==st.player)ok=false;
 if(st.nb&&!(d.nb!==''&&+d.nb>=+st.nb))ok=false;if(st.cut&&d.cut!=='available'&&d.cut!=='taken')ok=false;if(st.chk&&d.chk!=='yes')ok=false;
 c.hidden=!ok;if(ok)n++;});
 if(f){var c=f.querySelector('.km-count');c.textContent='';var b=document.createElement('b');b.textContent=n;c.appendChild(b);}}
if(f)f.querySelectorAll('button.chip').forEach(function(b){b.addEventListener('click',function(){var k=b.dataset.k,on=b.getAttribute('aria-pressed')==='true';
 f.querySelectorAll('button.chip[data-k="'+k+'"]').forEach(function(o){o.setAttribute('aria-pressed','false')});
 st[k]=on?null:b.dataset.v;if(!on)b.setAttribute('aria-pressed','true');draw();});});
document.querySelectorAll('button.km-play').forEach(function(b){b.addEventListener('click',function(){
 var box=b.closest('.km-card').querySelector('.km-player');box.hidden=false;
 if(window.afClip)window.afClip(box,{v:b.dataset.v,s:+b.dataset.s,e:+b.dataset.e,fb:{m:b.dataset.mt||'',g:b.dataset.g||'',st:[]}});});});
draw();})();
</script>"""


KM = load(pathlib.Path(__file__).resolve().parent.parent)


def assets(html):
    """Add the CSS and script to a built page that carries key-moment cards (nothing otherwise)."""
    if 'class="km-card"' not in html and 'class="km-chips"' not in html:
        return html
    return html.replace("</style>", CSS + "</style>", 1).replace("</body>", JS + "</body>", 1)
