#!/usr/bin/env python3
"""Writes panel_editor/FM1EXXL-panel-editor.html: the FM1EXXL panel layout editor (one HTML file, opens in any browser,
nothing to install). It shows every page and view of the plugin at its real size (1280 x 628), and lets you move and size
every control (drag, corner handle, arrow keys), edit the captions, hide a control, align several, and export
art/layout.json + art/captions.json, which tools/gen.py builds the plugin from.   python3 tools/editor.py"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    lay = json.load(open(os.path.join(ROOT, "art", "layout.json")))
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import gen
    _, caps = gen.params()
    cpath = os.path.join(ROOT, "art", "captions.json")
    if os.path.exists(cpath):
        caps.update(json.load(open(cpath)))
    data = {"controls": lay["controls"], "captions": caps, "pages": gen.PAGES, "views": gen.VIEWS}
    html = TEMPLATE.replace("/*DATA*/", json.dumps(data))
    os.makedirs(os.path.join(ROOT, "panel_editor"), exist_ok=True)
    open(os.path.join(ROOT, "panel_editor", "FM1EXXL-panel-editor.html"), "w").write(html)
    print("panel_editor/FM1EXXL-panel-editor.html")


TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>FM1EXXL panel editor</title>
<style>
 body{margin:0;background:#141312;color:#ece8e0;font:16px/1.3 "Titillium Web",system-ui,sans-serif}
 #bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:10px 12px;background:#1f1d1b;border-bottom:1px solid #000}
 #bar button,#bar select,#bar input{font:inherit;background:#3a3733;color:#ece8e0;border:1px solid #000;border-radius:6px;padding:6px 10px}
 #bar button.on{background:#5a3f86;border-color:#b080f5}
 #wrap{padding:14px;overflow:auto}
 #page{position:relative;width:1280px;height:628px;background:#1f1d1b;transform-origin:0 0;box-shadow:0 0 0 1px #000}
 .c{position:absolute;box-sizing:border-box;border-radius:12px;cursor:move;display:flex;align-items:center;justify-content:center;
    text-align:center;font-weight:700;overflow:hidden;user-select:none}
 .tile{background:linear-gradient(#46433e,#2c2a26);border:2px solid #141311;box-shadow:0 5px 7px rgba(0,0,0,.6),inset 0 2px 0 rgba(255,250,240,.25)}
 .tray{background:#161513;border:2px solid #0e0d0c;border-radius:16px;box-shadow:0 2px 0 #34312d;cursor:move}
 .screen{background:#0a0a0a;border:2px solid #3c3934;border-radius:2px;color:#777}
 .sel{outline:3px solid #b080f5;outline-offset:1px;z-index:5}
 .hid{opacity:.25}
 .id{position:absolute;left:4px;top:2px;font:11px monospace;color:#b080f5;opacity:.9}
 .h{position:absolute;right:-6px;bottom:-6px;width:14px;height:14px;background:#b080f5;border-radius:3px;cursor:nwse-resize}
 #side{padding:8px 14px}
 #side input{width:70px;font:inherit;background:#2a2824;color:#ece8e0;border:1px solid #000;border-radius:4px;padding:3px}
 #cap{width:260px!important}
 small{color:#a8a49c}
</style></head><body>
<div id="bar">
 <select id="pg"></select><select id="vw"></select>
 <button id="grid">Snap 2 px</button>
 <button id="al">Align left</button><button id="at">Align top</button><button id="sw">Same width</button><button id="sh">Same height</button>
 <button id="hide">Hide / show</button><button id="undo">Undo</button>
 <button id="ex">Export layout.json</button><button id="exc">Export captions.json</button>
 <small>Click a control, drag it, drag the purple corner to size it, arrow keys move 1 px (Shift: 10). Shift-click for several.</small>
</div>
<div id="side">Selected: <b id="sid">-</b> &nbsp; x <input id="fx"> y <input id="fy"> w <input id="fw"> h <input id="fh">
 &nbsp; caption <input id="cap"> <small id="note"></small></div>
<div id="wrap"><div id="page"></div></div>
<script>
const D=/*DATA*/;
const C=D.controls, CAP=D.captions; let sel=[], snap=2, hist=[], SC=1;
const pg=document.getElementById('pg'), vw=document.getElementById('vw'), P=document.getElementById('page');
D.pages.forEach(p=>pg.add(new Option(p,p)));
function views(){vw.innerHTML='';D.views[pg.value].forEach(v=>vw.add(new Option(v,v)));}
function inView(c){ if(c.page!==pg.value) return false; if(c.view===vw.value) return true;
  return pg.value==='PARAMETERS'&&vw.value==='Zoom'&&c.view==='Main'&&!c.zoom_hide; }
function label(c){ if(c.cap) return CAP[c.cap]||''; if(c.kind==='strip') return 'Q-LINK '+c.key.slice(2); if(c.kind==='name_tile') return c.key[0].toUpperCase()+'  FIRMWARE';
  if(c.kind==='list') return 'LIST ('+c.rows+' rows)'; if(c.kind==='screen') return 'FM-1 SCREEN'; if(c.kind==='text_tile') return 'FOLDER'; if(c.kind==='value_tile') return (CAP[c.cap]||'')+' / VALUE'; return ''; }
function draw(){ P.innerHTML=''; C.filter(inView).sort((a,b)=>(a.kind==='tray'?0:1)-(b.kind==='tray'?0:1)).forEach(c=>{
  const e=document.createElement('div'); e.className='c '+(c.kind==='tray'?'tray':c.kind==='screen'?'screen':'tile')+(sel.includes(c)?' sel':'')+(c.hidden?' hid':'');
  Object.assign(e.style,{left:c.x+'px',top:c.y+'px',width:c.w+'px',height:c.h+'px',fontSize:Math.min(c.tsize||30,c.h*0.5)+'px'});
  if(c.kind!=='tray'){ e.textContent=label(c); }
  const id=document.createElement('span'); id.className='id'; id.textContent=c.id; e.appendChild(id);
  if(sel.includes(c)){ const h=document.createElement('div'); h.className='h'; e.appendChild(h); h.onmousedown=ev=>drag(ev,c,true); }
  e.onmousedown=ev=>{ if(ev.target.className==='h') return; if(ev.shiftKey){ sel.includes(c)?sel.splice(sel.indexOf(c),1):sel.push(c);} else if(!sel.includes(c)) sel=[c]; draw(); drag(ev,c,false); };
  P.appendChild(e); }); fields(); }
function push(){ hist.push(JSON.stringify(C)); if(hist.length>200) hist.shift(); }
function drag(ev,c,size){ ev.preventDefault(); push(); const x0=ev.clientX,y0=ev.clientY; const st=sel.map(s=>[s,s.x,s.y,s.w,s.h]);
  const mv=e=>{ let dx=Math.round((e.clientX-x0)/SC/snap)*snap, dy=Math.round((e.clientY-y0)/SC/snap)*snap;
    st.forEach(([s,x,y,w,h])=>{ if(size&&s===c){ s.w=Math.max(16,w+dx); s.h=Math.max(16,h+dy);} else if(!size){ s.x=x+dx; s.y=y+dy; }
      s.x=Math.max(0,Math.min(1280-s.w,s.x)); s.y=Math.max(0,Math.min(628-s.h,s.y)); }); draw(); };
  const up=()=>{ removeEventListener('mousemove',mv); removeEventListener('mouseup',up); }; addEventListener('mousemove',mv); addEventListener('mouseup',up); }
function fields(){ const c=sel[0]; document.getElementById('sid').textContent=c?c.id:'-';
  ['x','y','w','h'].forEach(k=>document.getElementById('f'+k).value=c?c[k]:'');
  const cap=document.getElementById('cap'); cap.value=c&&c.cap?CAP[c.cap]||'':''; cap.disabled=!(c&&c.cap&&c.cap.startsWith('cap_'));
  document.getElementById('note').textContent=c&&c.cap&&!c.cap.startsWith('cap_')?'(this text comes from the plugin: machine and channel)':''; }
['x','y','w','h'].forEach(k=>document.getElementById('f'+k).onchange=e=>{ if(!sel[0]) return; push(); sel[0][k]=parseInt(e.target.value)||0; draw(); });
document.getElementById('cap').onchange=e=>{ const c=sel[0]; if(c&&c.cap){ CAP[c.cap]=e.target.value.toUpperCase(); draw(); } };
document.getElementById('grid').onclick=e=>{ snap=snap===2?10:snap===10?1:2; e.target.textContent='Snap '+snap+' px'; };
const al=(k,f)=>()=>{ if(sel.length<2) return; push(); const v=f(sel.map(s=>s[k])); sel.forEach(s=>s[k]=v); draw(); };
document.getElementById('al').onclick=al('x',a=>Math.min(...a)); document.getElementById('at').onclick=al('y',a=>Math.min(...a));
document.getElementById('sw').onclick=al('w',a=>a[0]); document.getElementById('sh').onclick=al('h',a=>a[0]);
document.getElementById('hide').onclick=()=>{ push(); sel.forEach(s=>s.hidden=!s.hidden); draw(); };
document.getElementById('undo').onclick=()=>{ if(!hist.length) return; const old=JSON.parse(hist.pop()); C.length=0; old.forEach(o=>C.push(o)); sel=[]; draw(); };
function save(name,obj){ const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([JSON.stringify(obj,null,1)],{type:'application/json'})); a.download=name; a.click(); }
document.getElementById('ex').onclick=()=>save('layout.json',{note:'FM1EXXL placement: page pixels (1280 x 628). Put it in art/ and run ./build.sh.',controls:C});
document.getElementById('exc').onclick=()=>{ const o={}; Object.keys(CAP).filter(k=>k.startsWith('cap_')).forEach(k=>o[k]=CAP[k]); save('captions.json',o); };
addEventListener('keydown',e=>{ if(!sel.length||e.target.tagName==='INPUT') return; const s=e.shiftKey?10:1; const d={ArrowLeft:[-s,0],ArrowRight:[s,0],ArrowUp:[0,-s],ArrowDown:[0,s]}[e.key];
  if(d){ e.preventDefault(); push(); sel.forEach(c=>{c.x+=d[0];c.y+=d[1];}); draw(); } });
pg.onchange=()=>{ views(); sel=[]; draw(); }; vw.onchange=()=>{ sel=[]; draw(); };
function fit(){ const s=Math.min(1,(innerWidth-30)/1280); SC=s; P.style.transform='scale('+s+')'; P.parentNode.style.height=(628*s+30)+'px'; }
addEventListener('resize',fit); views(); draw(); fit();
</script></body></html>
"""

if __name__ == "__main__":
    main()
