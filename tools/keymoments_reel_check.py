#!/usr/bin/env python3
"""Check the finder and its reel with made-up moments, in a real browser with the network cut.

    python tools/keymoments_reel_check.py        (needs node with Playwright; exit 1 on any failure)

Nothing is written to the site. The YouTube player is replaced by a stand-in that calls onEnd, so this checks
the order, the clip times and that changing the filter stops the reel, not YouTube itself.
"""
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import keymoments as km  # noqa: E402

M = [dict(id=f"m{i}", match="x", phase="Build-up" if i < 3 else "Finish", team="A", read="r", title=f"clip {i}", still="",
          ball_lost=i != 1, half="Own half" if i == 0 else "own half", set_piece="corner" if i == 1 else "none", v="v%d" % i if i != 2 else None, s=i * 10, e=i * 10 + 5) for i in range(5)]
Q = [dict(id="lost", question="Where did we lose the ball in our own half?", us=True, read="Balls lost.",
          spec={"team": "us", "ball_lost": True, "half": "own half"})]
JS = r"""
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:844}});
const bad=[],errs=[];await p.route('**/*',r=>/^(file|data|blob):/.test(r.request().url())?r.continue():(bad.push(r.request().url()),r.abort()));
p.on('pageerror',e=>errs.push(String(e)));
await p.addInitScript(()=>{window.log=[];window.afClip=(box,o)=>{box.__af={o,p:{pauseVideo(){window.log.push('stop')}}};window.log.push([o.v,o.s,o.e]);
 setTimeout(()=>{if(box.__af.o.onEnd)box.__af.o.onEnd()},60)}});
await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),q=s=>document.querySelector(s),go=q('.km-reel-go'),n=()=>go.querySelector('b').textContent;
 const o={all:n()};q('.km-ask').click();o.asked=n();o.cards=q('.km-count b').textContent;o.gone=q('.km-novideo').hidden?'':q('.km-novideo').textContent;go.click();await w(500);o.played=window.log.slice();
 window.log=[];go.click();await w(20);q('button.chip[data-v="Finish"]').click();await w(300);o.stopped=window.log.slice();q('.km-ask[data-q=corner]').click();o.corner=q('.km-count b').textContent;q('.km-ask[data-q=corner]').click();q('button.chip[data-v="Finish"]').click();o.after=n();
 q('button.chip[data-k="phase"][data-v="Finish"]').click();o.wide=[...q('#find-the-moment').querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).length;return o});
await b.close();const s=JSON.stringify,ok=r.all==='4'&&r.asked==='3'&&r.cards==='4'&&r.corner==='1'&&r.gone==='1 of these have no video here'&&s(r.played)===s([['v0',0,5],['v3',30,35],['v4',40,45]])
 &&s(r.stopped)===s(['stop',['v0',0,5],'stop'].slice(r.stopped[0]==='stop'?0:1))&&r.after==='2'&&!r.wide&&!bad.length&&!errs.length;
console.log(s({ok,...r,bad,errs}));process.exit(ok?0:1)})();
"""


def main():
    data = {"enabled": True, "moments": M}
    for m in M:                                     # the page filter and its Python twin agree
        assert km.matches(m, Q[0]["spec"], "A") == bool(m["ball_lost"])
        assert km.matches(m, {"set_piece": ["corner"]}, "A") == (m["set_piece"] == "corner")
    km.SAVED_Q = Q + [dict(id="corner", question="Our corners?", us=True, read="Corners.", spec={"team": "us", "set_piece": ["corner"]})]
    html = km.assets("<!doctype html><meta name=viewport content='width=device-width'><style></style><body>"
                     + km.strip(data, "x") + km.finder(data, ["x"]) + "</body>")
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "p.html").write_text(html, encoding="utf-8")
        (pathlib.Path(t) / "c.js").write_text(JS)
        return subprocess.run(["node", f"{t}/c.js", f"{t}/p.html"]).returncode


if __name__ == "__main__":
    sys.exit(main())
