"""Key moments on the desk (Afritech Sports key-moment layer, 12 Dec 2026).

Reads src/data/key-moments.json, written by the automatic pipeline of the pinned afritech_matchdata
package (requirements-keymoments.txt). Nothing here asks a person to place a player or tag a moment.

* Match reports get a "Key moments, drawn" strip: one card per moment with the drawn frame, the READ
  line, the facts and a button that plays the moment through the desk's own clip player.
* Each page with moments gets "Find the moment": chips for phase, player, team, opponents bypassed,
  cutback available and checked before receiving. Every word is page text, so the four-language build
  translates it; the chips filter cards already on the page.
* Above the chips, "Ask your match": the saved questions of the pinned package (copied into
  src/data/saved-questions.json by tools/sync_saved_questions.py). Pressing one filters the cards and shows
  "How we read your question". A question shows only when a moment on the page answers it. Questions that
  say "we" get a team switch ("Ask for") with the two teams on the page. No free-text box.
* One request, one reel (28 Dec 2026): with two or more clips on show, "Play these clips in a row" plays them
  one after the other in the finder, in page order, through the same clip player. The viewer never leaves the desk.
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
SAVED = "src/data/saved-questions.json"
LABEL = "Estimated automatically from match video by Afritech Sports"


def load(root):
    p = root / DATA
    km = json.loads(p.read_text()) if p.exists() else {}
    km.setdefault("enabled", False)
    km.setdefault("moments", [])
    return km


def load_saved(root):
    p = root / SAVED
    return json.loads(p.read_text(encoding="utf-8"))["questions"] if p.exists() else []


def matches(m, spec, us=None):
    """Python twin of the page script's filter (and of afritech_matchdata.ask.spec_filter_reference)."""
    low = lambda k: m.get(k).lower() if isinstance(m.get(k), str) else m.get(k)
    t = spec.get("team")
    if spec.get("actions") and m.get("action") not in spec["actions"]:
        return False
    if t == "us" and m.get("team") != us:
        return False
    if t == "them" and (m.get("team") is None or m.get("team") == us):
        return False
    if t not in (None, "us", "them") and m.get("team") != t:
        return False
    if spec.get("phase") and low("phase") != spec["phase"].lower():
        return False
    for k in ("zone", "half", "control_state", "directness"):
        if spec.get(k) and low(k) != spec[k].lower():
            return False
    if spec.get("group_by") in ("directness", "control_state") and not m.get(spec["group_by"]):
        return False
    if spec.get("min_bypassed") is not None and not (m.get("opponents_bypassed") is not None and m["opponents_bypassed"] >= spec["min_bypassed"]):
        return False
    if spec.get("min_defenders_bypassed") is not None and not (
            m.get("defenders_bypassed") is not None and m["defenders_bypassed"] >= spec["min_defenders_bypassed"]):
        return False
    if spec.get("midfield_line_broken") and not m.get("midfield_line_broken"):
        return False
    if spec.get("cutback") and m.get("cutback") not in spec["cutback"]:
        return False
    if spec.get("checked") and m.get("checked_before_receiving") not in spec["checked"]:
        return False
    if spec.get("set_piece") and m.get("set_piece") not in spec["set_piece"]:
        return False
    for k in ("goal_start", "ball_lost", "arrived"):
        if spec.get(k) and not m.get(k):
            return False
    return True


def ask_block(ms, saved):
    """Saved-question buttons for the moments on one page ('' when none answers anything)."""
    teams = sorted({m["team"] for m in ms if m.get("team")})
    shown = []
    for q in saved:
        for_teams = [t for t in teams if any(matches(m, q["spec"], t) for m in ms)] if q["us"] else \
            ([None] if any(matches(m, q["spec"]) for m in ms) else [])
        if for_teams:
            shown.append((q, for_teams))
    if not shown:
        return ""
    us_teams = sorted({t for q, ft in shown if q["us"] for t in ft})
    switch = ""
    if us_teams:
        switch = ('<div class="km-row km-asks-for"><span class="km-lab">Ask for</span>' + "".join(
            f'<button class="chip" type="button" data-us="{H.escape(t)}" aria-pressed="{"true" if i == 0 else "false"}">'
            f'<span translate="no">{H.escape(t)}</span></button>' for i, t in enumerate(us_teams)) + "</div>")
    btns = "".join(
        f'<button class="km-ask" type="button" aria-pressed="false" data-q="{H.escape(q["id"])}" '
        f'data-spec="{H.escape(json.dumps(q["spec"]))}" data-teams="{H.escape(json.dumps(ft))}">{H.escape(q["question"])}</button>'
        for q, ft in shown)
    reads = "".join(f'<span class="km-rl" data-q="{H.escape(q["id"])}" hidden>{H.escape(q["read"])}</span>' for q, _ in shown)
    return (f'<div class="km-asks"><p class="km-lab">Ask your match</p>{switch}<div class="km-ask-list">{btns}</div>'
            f'<div class="km-howread" hidden><p class="km-lab">How we read your question</p>'
            f'<p><b class="km-rt" translate="no"></b>{reads}</p></div></div>')


def on(km):
    return bool(km.get("enabled")) and bool(km.get("moments"))


def for_match(km, mid):
    return [m for m in km["moments"] if m.get("match") == mid] if on(km) else []


READS = ("action", "team", "phase", "zone", "control_state", "directness", "opponents_bypassed", "defenders_bypassed",
         "midfield_line_broken", "cutback", "checked_before_receiving", "goal_start", "ball_lost", "half", "arrived", "set_piece")


def _card(m):
    facts = "".join(f'<span class="km-fact">{H.escape(f)}</span>' for f in m.get("facts", [])[:3])
    nb = m.get("opponents_bypassed")
    btn = ""
    if m.get("v") and m.get("s") is not None:
        btn = (f'<button class="km-play" type="button" data-v="{H.escape(m["v"])}" data-s="{m["s"]}" data-e="{m["e"]}" '
               f'data-mt="{H.escape(m.get("mt", ""))}" data-g="{H.escape(m.get("title", ""))}">&#9654; Watch the moment</button>')
    return (f'<article class="km-card" data-phase="{H.escape(m.get("phase") or "")}" data-team="{H.escape(m.get("team") or "")}" '
            f'data-player="{H.escape(m.get("player") or "")}" data-nb="{"" if nb is None else int(nb)}" '
            f'data-cut="{H.escape(m.get("cutback") or "")}" data-chk="{H.escape(m.get("checked_before_receiving") or "")}" '
            f'data-m="{H.escape(json.dumps({k: m.get(k) for k in READS}))}">'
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
            f'<p>Pick a chip and only the key moments that match stay on the page; each one plays its clip in place.</p></div>'
            f'{ask_block(ms, SAVED_Q)}{rows}'
            f'<p class="km-count" aria-live="polite"></p>'
            f'<p class="km-novideo" hidden><b></b> <span>of these have no video here</span></p>'
            f'<div class="km-reel" hidden><button class="km-reel-go" type="button">&#9654; <span>Play these clips in a row</span> <b></b></button>'
            f'<p class="km-now" aria-live="polite"></p><div class="km-player" hidden></div></div></section>')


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
.km-count,.km-now{font-weight:700}
.km-reel-go{font-family:inherit;font-weight:800;font-size:16px;background:#006CD2;color:#fff;border:0;border-radius:10px;padding:12px 16px;min-height:44px;cursor:pointer}
.km-asks{margin:6px 0 14px}
.km-ask-list{display:flex;flex-direction:column;gap:8px;margin:6px 0}
.km-ask{font-family:inherit;font-weight:700;font-size:16px;text-align:left;border:2px solid #1B2C55;background:#EEF1F7;color:#1B2C55;border-radius:12px;padding:11px 14px;min-height:44px;cursor:pointer}
.km-ask[aria-pressed=true]{background:#1B2C55;color:#fff}
.km-asks-for button.chip{border-color:#16843D;color:#106A30}
.km-asks-for button.chip[aria-pressed=true]{background:#16843D;color:#fff}
.km-howread{background:#EAF4EE;border-left:4px solid #16843D;border-radius:10px;padding:10px 14px;margin:8px 0}
.km-howread .km-lab{color:#106A30}
.km-howread p{margin:2px 0;font-size:17px}
.km-rt:not(:empty)::after{content:" · "}
@media(max-width:600px){.km-lab{min-width:100%}.km-strip{grid-template-columns:1fr}}
"""

JS = """<script>
(function(){
var f=document.getElementById('find-the-moment'),st={};
var ask={q:null,spec:null,us:null};
function fits(m,s,us){if(s.actions&&s.actions.indexOf(m.action)<0)return false;var t=s.team;
 if(t==='us'&&m.team!==us)return false;if(t==='them'&&(m.team==null||m.team===us))return false;
 if(t&&t!=='us'&&t!=='them'&&m.team!==t)return false;
 if(s.phase&&String(m.phase||'').toLowerCase()!==s.phase.toLowerCase())return false;
 var ks=['zone','half','control_state','directness'];for(var i=0;i<ks.length;i++){if(s[ks[i]]&&String(m[ks[i]]||'').toLowerCase()!==s[ks[i]].toLowerCase())return false;}
 if((s.group_by==='directness'||s.group_by==='control_state')&&!m[s.group_by])return false;
 if(s.min_bypassed!=null&&!(m.opponents_bypassed!=null&&m.opponents_bypassed>=s.min_bypassed))return false;
 if(s.min_defenders_bypassed!=null&&!(m.defenders_bypassed!=null&&m.defenders_bypassed>=s.min_defenders_bypassed))return false;
 if(s.midfield_line_broken&&!m.midfield_line_broken)return false;
 if(s.cutback&&s.cutback.indexOf(m.cutback)<0)return false;
 if(s.checked&&s.checked.indexOf(m.checked_before_receiving)<0)return false;
 if(s.set_piece&&s.set_piece.indexOf(m.set_piece)<0)return false;
 if((s.goal_start&&!m.goal_start)||(s.ball_lost&&!m.ball_lost)||(s.arrived&&!m.arrived))return false;return true;}
function draw(){var n=0;document.querySelectorAll('.km-card').forEach(function(c){var d=c.dataset,ok=true;
 if(ask.spec){ok=fits(JSON.parse(d.m||'{}'),ask.spec,ask.us);c.hidden=!ok;if(ok)n++;return;}
 if(st.phase&&d.phase!==st.phase)ok=false;if(st.team&&d.team!==st.team)ok=false;if(st.player&&d.player!==st.player)ok=false;
 if(st.nb&&!(d.nb!==''&&+d.nb>=+st.nb))ok=false;if(st.cut&&d.cut!=='available'&&d.cut!=='taken')ok=false;if(st.chk&&d.chk!=='yes')ok=false;
 c.hidden=!ok;if(ok)n++;});
 if(f){var c=f.querySelector('.km-count');c.textContent='';var b=document.createElement('b');b.textContent=n;c.appendChild(b);reelSet();}}
/* one reel: the clips on show, one after the other. Changing the filter stops it. */
var reel=f&&f.querySelector('.km-reel'),run=0;
function reelSet(){if(!reel)return;run++;var box=reel.querySelector('.km-player');
 if(box.__af){try{box.__af.o.onEnd=null;box.__af.p.pauseVideo()}catch(x){}}
 box.hidden=true;reel.querySelector('.km-now').textContent='';
 reel._c=[].slice.call(document.querySelectorAll('.km-card:not([hidden]) button.km-play'));
 var gone=document.querySelectorAll('.km-card:not([hidden])').length-reel._c.length,nv=f.querySelector('.km-novideo');
 nv.hidden=!gone;nv.querySelector('b').textContent=gone;
 reel.hidden=reel._c.length<2;reel.querySelector('.km-reel-go b').textContent=reel._c.length;}
function reelPlay(i,me){var b=reel._c[i],d=b.dataset,box=reel.querySelector('.km-player');if(me!==run)return;box.hidden=false;
 reel.querySelector('.km-now').textContent=(i+1)+' / '+reel._c.length+'  '+b.closest('.km-card').querySelector('h4').textContent;
 var go=i+1<reel._c.length?function(){reelPlay(i+1,me)}:null;
 if(window.afClip)window.afClip(box,{v:d.v,s:+d.s,e:+d.e,next:go,onEnd:go,fb:{m:d.mt||'',g:d.g||'',st:[]}});}
if(reel)reel.querySelector('.km-reel-go').addEventListener('click',function(){reelPlay(0,++run)});
function clearAsk(){ask.q=ask.spec=null;if(!f)return;f.querySelectorAll('.km-ask').forEach(function(o){o.setAttribute('aria-pressed','false')});
 var h=f.querySelector('.km-howread');if(h)h.hidden=true;}
function showAsk(){var h=f.querySelector('.km-howread');if(!h)return;h.hidden=!ask.q;
 f.querySelectorAll('.km-rl').forEach(function(r){r.hidden=r.dataset.q!==ask.q});
 h.querySelector('.km-rt').textContent=(ask.spec&&ask.spec.team==='us')?ask.us:'';}
if(f){var sw=f.querySelectorAll('.km-asks-for button.chip');sw.forEach(function(b){if(b.getAttribute('aria-pressed')==='true')ask.us=b.dataset.us;
 b.addEventListener('click',function(){sw.forEach(function(o){o.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');ask.us=b.dataset.us;showAsk();draw();});});
 f.querySelectorAll('.km-ask').forEach(function(b){b.addEventListener('click',function(){var on=b.getAttribute('aria-pressed')==='true';clearAsk();
  if(!on){ask.q=b.dataset.q;ask.spec=JSON.parse(b.dataset.spec);var ts=JSON.parse(b.dataset.teams);
   if(ask.spec.team==='us'&&ts.indexOf(ask.us)<0&&ts.length){ask.us=ts[0];sw.forEach(function(o){o.setAttribute('aria-pressed',o.dataset.us===ask.us?'true':'false')});}
   b.setAttribute('aria-pressed','true');st={};f.querySelectorAll('button.chip[data-k]').forEach(function(o){o.setAttribute('aria-pressed','false')});}
  showAsk();draw();});});}
if(f)f.querySelectorAll('button.chip[data-k]').forEach(function(b){b.addEventListener('click',function(){clearAsk();var k=b.dataset.k,on=b.getAttribute('aria-pressed')==='true';
 f.querySelectorAll('button.chip[data-k="'+k+'"]').forEach(function(o){o.setAttribute('aria-pressed','false')});
 st[k]=on?null:b.dataset.v;if(!on)b.setAttribute('aria-pressed','true');draw();});});
document.querySelectorAll('button.km-play').forEach(function(b){b.addEventListener('click',function(){
 var box=b.closest('.km-card').querySelector('.km-player');box.hidden=false;
 if(window.afClip)window.afClip(box,{v:b.dataset.v,s:+b.dataset.s,e:+b.dataset.e,fb:{m:b.dataset.mt||'',g:b.dataset.g||'',st:[]}});});});
draw();})();
</script>"""


KM = load(pathlib.Path(__file__).resolve().parent.parent)
SAVED_Q = load_saved(pathlib.Path(__file__).resolve().parent.parent)


def assets(html):
    """Add the CSS and script to a built page that carries key-moment cards (nothing otherwise)."""
    if 'class="km-card"' not in html and 'class="km-chips"' not in html:
        return html
    return html.replace("</style>", CSS + "</style>", 1).replace("</body>", JS + "</body>", 1)
