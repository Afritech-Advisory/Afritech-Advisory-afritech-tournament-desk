"""Match motion cards (Andrew, 29 Nov 2026, Gatekeeper 5A-D, 5B-D).

Every finished African match card (nation page match reports and the Results grid on the main page)
plays once when it comes into view: the score counts up, the key numbers count up and the
"Goals by half" bars fill. A small Replay button plays it again. Reduced motion: nothing moves.
Built from the same match data as the reports; nothing is typed by hand.
"""
import html as H
import re


def half(minute):
    m = str(minute).strip().strip("'")
    base = int(m.split("+")[0])
    return 1 if base <= 45 else 2


def halves(m):
    """Goals by half for each side, from the goal list. Empty when the list does not add up to the score."""
    goals = m.get("goals") or []
    a, b = (int(x) for x in re.findall(r"\d+", m["score"])[:2])
    if len(goals) != a + b or not goals:
        return ""
    c = {(t, h): 0 for t in (m["home"], m["away"]) for h in (1, 2)}
    for g in goals:
        if g["team"] not in (m["home"], m["away"]):
            return ""
        c[(g["team"], half(g["min"]))] += 1
    if c[(m["home"], 1)] + c[(m["home"], 2)] != a:
        return ""
    top = max(c.values()) or 1
    rows = []
    for h, lab in ((1, "First half"), (2, "Second half")):
        x, y = c[(m["home"], h)], c[(m["away"], h)]
        rows.append(f'<div class="mo-row"><span class="mo-n">{x}</span>'
                    f'<span class="mo-l"><i style="--w:{100 * x / top:.0f}%"></i></span><span class="mo-h">{lab}</span>'
                    f'<span class="mo-r"><i style="--w:{100 * y / top:.0f}%"></i></span><span class="mo-n">{y}</span></div>')
    return (f'<div class="mo-bars" role="img" aria-label="Goals by half"><p class="mo-t"><span>{H.escape(m["home"])}</span>'
            f'<b>Goals by half</b><span>{H.escape(m["away"])}</span></p>{"".join(rows)}</div>')


def score(s):
    return f'<b class="mo-sc" data-to="{H.escape(s)}">{H.escape(s)}</b>'


def replay():
    return '<button class="mo-rp" type="button" hidden>&#8635; Replay</button>'


CSS = """
.mo-bars{margin:14px 0 6px;padding:12px 14px;background:#E4EAF3;border-radius:12px}
.mo-t{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin:0 0 8px;font-size:13px;color:#1B2C55}
.mo-t b{font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:#106A30}
.mo-t span{font-weight:700}
.mo-row{display:grid;grid-template-columns:22px 1fr auto 1fr 22px;align-items:center;gap:8px;margin:6px 0}
.mo-h{font-size:13px;color:#1B2C55;white-space:nowrap;text-align:center;min-width:86px}
.mo-n{font-weight:700;color:#1B2C55;text-align:center}
.mo-l,.mo-r{height:10px;background:#EEF1F7;border-radius:6px;overflow:hidden;display:flex}
.mo-l{justify-content:flex-end}
.mo-l i,.mo-r i{display:block;height:100%;width:var(--w);border-radius:6px;transition:width .9s ease-out}
.mo-l i{background:#1B2C55}.mo-r i{background:#16843D}
.mo-wait .mo-l i,.mo-wait .mo-r i{width:0}
.mo-rp{display:inline-block;margin:6px 0 0;padding:6px 12px;font:600 13px/1 inherit;color:#1B2C55;background:#E4EAF3;border:1px solid #1B2C55;border-radius:999px;cursor:pointer}
.mo-rp:focus-visible{outline:3px solid #16843D;outline-offset:2px}
@media (prefers-reduced-motion:reduce){.mo-l i,.mo-r i{transition:none}.mo-rp{display:none}}
"""

JS = """<script>(function(){
if(!('IntersectionObserver' in window))return;
if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var cards=document.querySelectorAll('.mr,.rc');
function nums(card){var out=[];card.querySelectorAll('.kn b').forEach(function(b){var t=b.textContent,m=t.match(/^(\\D*)(\\d+)(\\D*)$/);if(m)out.push([b,m[1],+m[2],m[3]])});return out}
function run(card){
  card.classList.add('mo-wait');var sc=card.querySelector('.mo-sc'),kn=nums(card),t0=null,D=900;
  var to=sc?sc.getAttribute('data-to').split('-').map(Number):null;
  requestAnimationFrame(function(){requestAnimationFrame(function(){card.classList.remove('mo-wait')})});
  function step(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/D),e=1-Math.pow(1-p,3);
    if(sc&&to)sc.textContent=Math.round(to[0]*e)+'-'+Math.round(to[1]*e);
    kn.forEach(function(k){k[0].textContent=k[1]+Math.round(k[2]*e)+k[3]});
    if(p<1)requestAnimationFrame(step);else{var r=card.querySelector('.mo-rp');if(r)r.hidden=false}}
  requestAnimationFrame(step)}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);run(e.target)}})},{threshold:.35});
cards.forEach(function(c){if(c.querySelector('.mo-sc')){io.observe(c);var r=c.querySelector('.mo-rp');if(r)r.addEventListener('click',function(){run(c)})}});
})();</script>"""


# Hero "still in" bar (Andrew, 1 Dec 2026): Africa's ten flags as one bar that runs down to the nations still in
# the tournament and back again, with the count going 10 to N. Worked out from the match reports: a nation is
# still in when its latest match is a knockout match it won (on goals or penalties). Reduced motion: the bar
# holds on the current state. Works with scripts off (CSS only).
def _won(m, name):
    a, b = (int(x) for x in re.findall(r"\d+", m["score"])[:2])
    if a == b and m.get("pens"):
        a, b = (int(x) for x in m["pens"].split("-"))
    return (a > b) if m["home"] == name else (b > a)


def still_in(nations, flag):
    rows = []
    for n in nations:
        played = [m for m in n.get("matches", []) if m.get("score")]
        last = played[-1] if played else None
        # Still in while a match is left to play (a semi-final loser plays for third place), or after a knockout win.
        alive = any(not m.get("score") for m in n.get("matches", [])) or bool(last and last.get("stage") and _won(last, n["name"]))
        rows.append((alive, n))
    rows.sort(key=lambda r: not r[0])
    total, live = len(rows), sum(1 for a, _ in rows if a)
    segs, k = [], 0
    for alive, n in rows:
        if alive:
            segs.append(f'<span class="sg in">{flag(n["flag"], n["name"])}<em translate="no">{H.escape(n["code"])}</em></span>')
        else:
            k += 1
            segs.append(f'<span class="sg out" style="--d:{(total - live - k) * 0.12:.2f}s">{flag(n["flag"], n["name"])}<em translate="no">{H.escape(n["code"])}</em></span>')
    return (f'<div class="still"><div class="st-num"><b class="st-a" aria-hidden="true">{total}</b><b class="st-b">{live}</b></div>'
            f'<p class="st-lab">African nations still in the tournament</p>'
            f'<div class="st-bar">{"".join(segs)}</div>'
            f'<p class="st-cap">Africa started with {total} of the 48 places.</p></div>')


STILL_CSS = """
.still{justify-self:stretch;display:grid;gap:10px;text-align:center;max-width:420px;margin-inline:auto;width:100%}
.st-num{position:relative;margin:0;height:clamp(84px,14vw,112px);font:700 clamp(84px,14vw,112px)/1 var(--display);color:#F4F7FB}
.hero .st-num b{position:absolute;inset:0;display:block;font:700 clamp(84px,14vw,112px)/1 var(--display);color:#F4F7FB;letter-spacing:0}
.st-a{opacity:0}
.st-lab{margin:0;font-size:16px;font-weight:600;color:#DCE5F0}
.st-bar{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px;padding:6px;border-radius:12px;background:rgba(255,255,255,.08)}
.sg{display:grid;justify-items:center;gap:4px;padding:8px 0 6px;border-radius:8px;background:#16843D}
.sg .fl{width:22px;height:15px;border-radius:2px}
.sg em{font-style:normal;font-size:11px;font-weight:700;letter-spacing:.02em;color:#fff}
.sg.out{background:rgba(255,255,255,.06)}
.sg.out .fl{filter:grayscale(1);opacity:.35}
.sg.out em{color:#8FA0BF}
.st-cap{margin:0;font-size:16px;color:#DCE5F0}
@media (max-width:520px){.st-bar{grid-template-columns:repeat(5,minmax(0,1fr))}}
@media (prefers-reduced-motion:no-preference){
.st-a{animation:stA 9s infinite}
.st-b{animation:stB 9s infinite}
.sg.out{animation:stSeg 9s infinite;animation-delay:var(--d,0s);animation-fill-mode:backwards}
.sg.out .fl{animation:stFl 9s infinite;animation-delay:var(--d,0s);animation-fill-mode:backwards}
.sg.out em{animation:stEm 9s infinite;animation-delay:var(--d,0s);animation-fill-mode:backwards}
}
@keyframes stA{0%,24%{opacity:1}32%,84%{opacity:0}92%,100%{opacity:1}}
@keyframes stB{0%,24%{opacity:0}32%,84%{opacity:1}92%,100%{opacity:0}}
@keyframes stSeg{0%,18%{background:#16843D}30%,80%{background:rgba(255,255,255,.06)}92%,100%{background:#16843D}}
@keyframes stFl{0%,18%{filter:none;opacity:1}30%,80%{filter:grayscale(1);opacity:.35}92%,100%{filter:none;opacity:1}}
@keyframes stEm{0%,18%{color:#fff}30%,80%{color:#8FA0BF}92%,100%{color:#fff}}
"""
