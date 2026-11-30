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
