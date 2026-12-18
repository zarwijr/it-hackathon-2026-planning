#!/usr/bin/env python3
"""Generate docs/demo.html (offline, standalone) from a real input/output pair.

Usage (from anywhere):
    python3 docs/build_demo.py                       # set_000003; uses ../data/train + out/ if both exist,
                                                     # otherwise examples/set_000003.{input,output}.json
    python3 docs/build_demo.py INPUT.json OUTPUT.json [-o docs/demo.html] [--decimals 2]

The embedded data is produced programmatically (no hand-typed coordinates).
Coordinates are rounded to --decimals for the *picture only*; the page shows
metrics computed from the embedded data. Exact validation stays with
submission/validator.py (`python run.py check input.json output.json`).
Only the Python standard library is used. The generated page has no external
resources and never uploads anything.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
EX_IN = PROJECT / "examples" / "set_000003.input.json"
EX_OUT = PROJECT / "examples" / "set_000003.output.json"
EXT_IN = PROJECT.parent / "data" / "train" / "set_000003.json"
EXT_OUT = PROJECT / "out" / "set_000003.json"
# Prefer the external pair only when both files exist; otherwise use the bundled
# public sample in examples/ (identical copies), so the demo is reproducible anywhere.
if EXT_IN.is_file() and EXT_OUT.is_file():
    DEF_IN, DEF_OUT = EXT_IN, EXT_OUT
else:
    DEF_IN, DEF_OUT = EX_IN, EX_OUT


def area(vs):
    s = 0.0
    for i in range(len(vs)):
        x1, y1 = vs[i]
        x2, y2 = vs[(i + 1) % len(vs)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def build_payload(inp, out, nd):
    r = lambda v: round(v, nd)
    pieces = []
    rad = {}
    for p in inp["pieces"]:
        if "radius" in p:
            rad[p["id"]] = float(p["radius"])
        pieces.append({"id": p["id"], "q": p.get("quantity", 1),
                       "a": (round(area(p["vertices"]), 3) if "vertices" in p
                             else round(3.141592653589793 * float(p["radius"]) ** 2, 3)
                             if "radius" in p else None)})
    pl = []
    for q in out["placements"]:
        item = {"s": q["set_id"], "p": q["piece_id"]}
        if "vertices" in q:
            item["v"] = [[r(x), r(y)] for x, y in q["vertices"]]
        elif "center" in q:  # circle: centre from output, radius from the input piece
            item["c"] = [r(q["center"][0]), r(q["center"][1])]
            if q["piece_id"] in rad:
                item["r"] = rad[q["piece_id"]]
        pl.append(item)
    return {"L": inp["L"], "W": inp["W"], "pieces": pieces, "pl": pl}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=str(DEF_IN))
    ap.add_argument("output", nargs="?", default=str(DEF_OUT))
    ap.add_argument("-o", "--out", default=str(HERE / "demo.html"))
    ap.add_argument("--decimals", type=int, default=2)
    a = ap.parse_args()
    inp = json.loads(Path(a.input).read_text())
    out = json.loads(Path(a.output).read_text())
    data = build_payload(inp, out, a.decimals)
    # same label whether the pair comes from examples/ (*.input.json / *.output.json) or from data/out
    norm = lambda n: n.replace(".input.json", ".json").replace(".output.json", ".json")
    label = norm(Path(a.output).name) + " + " + norm(Path(a.input).name)
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    html = (TEMPLATE.replace("__DATA__", blob)
            .replace("__LABEL__", label.replace("<", "").replace(">", "")))
    Path(a.out).write_text(html, encoding="utf-8")
    sets = {q["s"] for q in data["pl"]}
    used = sum(area(q["v"]) if "v" in q else 3.141592653589793 * q.get("r", 0) ** 2
               for q in data["pl"])
    cloth = data["L"] * data["W"]
    print(f"wrote {a.out} ({len(html)/1024:.0f} KiB); placements={len(data['pl'])} "
          f"sets={len(sets)} used={used:.1f} WA={cloth-used:.1f} util={used/cloth:.4%}",
          file=sys.stderr)


TEMPLATE = r'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo xếp bộ rập 2D</title>
<style>
:root{--bg:#0f172a;--card:#1e293b;--fg:#e2e8f0;--mut:#94a3b8;--acc:#38bdf8;--ok:#4ade80}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
header{padding:16px 24px;border-bottom:1px solid #334155}
h1{margin:0;font-size:20px}header p{margin:4px 0 0;color:var(--mut);font-size:13px}
main{padding:16px 24px;max-width:1500px;margin:auto}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.card{background:var(--card);border-radius:10px;padding:10px 14px}
.card b{display:block;font-size:22px;color:var(--acc)}.card span{color:var(--mut);font-size:12px}
.panel{background:var(--card);border-radius:10px;padding:12px;margin-bottom:14px}
#cloth{width:100%;height:auto;background:#f8fafc;border-radius:6px;display:block}
.piece{stroke:#0f172a;stroke-width:.6;vector-effect:non-scaling-stroke;cursor:pointer;transition:opacity .15s}
.dim{opacity:.12}.sel{stroke-width:1.6}
.row{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
button,select,label.btn{background:#334155;color:var(--fg);border:0;border-radius:6px;padding:6px 12px;font:inherit;cursor:pointer}
button:hover,label.btn:hover{background:#475569}input[type=file]{display:none}
#chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:2px solid transparent;border-radius:14px;padding:1px 9px;font-size:12px;color:#0f172a;cursor:pointer;font-weight:600}
.chip.on{border-color:#fff}
#msg{color:var(--mut);font-size:13px}#msg.err{color:#fca5a5}
small,.note{color:var(--mut);font-size:12px}
.ok{color:var(--ok)}
</style></head><body>
<header><h1>Tối ưu hóa xếp bộ rập 2D cho ngành may với ràng buộc khoảng cách cắt</h1>
<p>Dữ liệu mặc định: <span id="label">__LABEL__</span> (nhúng sẵn, sinh bằng <code>docs/build_demo.py</code>). Mọi thao tác chạy cục bộ trong trình duyệt, không tải lên đâu cả.</p></header>
<main>
<div class="cards" id="cards"></div>
<div class="panel">
 <div class="row">
  <label class="btn">Chọn input (.json)<input id="fin" type="file" accept=".json,application/json"></label>
  <label class="btn">Chọn output (.json)<input id="fout" type="file" accept=".json,application/json"></label>
  <button id="reset">Về dữ liệu mặc định</button>
  <button id="clear">Bỏ chọn bộ</button>
  <span id="msg"></span>
 </div>
 <svg id="cloth" role="img" aria-label="Sơ đồ xếp rập trên khổ vải"></svg>
 <p class="note">Mỗi màu là một bộ (set_id). Nhấp vào một mảnh hoặc một ô màu bên dưới để làm nổi bật đúng bộ đó; nhấp lại hoặc nhấn Esc để bỏ chọn. Trục: mm. Thanh tỉ lệ nằm góc dưới trái.</p>
 <div id="chips"></div>
 <p id="sel" class="note"></p>
</div>
<div class="panel"><b>Kiểm tra nhanh trong trình duyệt</b> <small>(đối chiếu số đếm và diện tích, KHÔNG thay validator chính thức: khoảng cách 1 mm, biên, 1e-6 do <code>submission/validator.py</code> kiểm tra)</small>
 <ul id="checks"></ul>
 <p class="note">Tọa độ vẽ trong bản mặc định được làm tròn 0,01 mm; chỉ số dùng đúng dữ liệu đã nhúng. WA = L·W − diện tích các mảnh đã đặt (diện tích vải không dùng); n = số bộ đầy đủ khác nhau trong output.</p></div>
</main>
<script>
"use strict";
var DEFAULT=__DATA__;
var NS="http://www.w3.org/2000/svg",state=null,selected=null;
function $(i){return document.getElementById(i)}
function el(t,a,txt){var e=document.createElement(t);if(a)for(var k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;return e}
function sv(t,a){var e=document.createElementNS(NS,t);if(a)for(var k in a)e.setAttribute(k,a[k]);return e}
function area(v){var s=0;for(var i=0;i<v.length;i++){var a=v[i],b=v[(i+1)%v.length];s+=a[0]*b[1]-b[0]*a[1]}return Math.abs(s)/2}
function num(x){return typeof x==="number"&&isFinite(x)}
function validVerts(v){return Array.isArray(v)&&v.length>=3&&v.every(function(p){return Array.isArray(p)&&p.length>=2&&num(p[0])&&num(p[1])})}
function fmt(x,d){return x.toLocaleString("vi-VN",{minimumFractionDigits:d,maximumFractionDigits:d})}
function color(s,idx){return "hsl("+Math.round((idx*137.508)%360)+",65%,62%)"}
/* normalise: input {L,W,pieces:[{id,quantity,vertices}]} ; output {placements:[{set_id,piece_id,vertices|center,radius}]} */
function fromRaw(inp,out){
  if(!inp||!num(inp.L)||!num(inp.W)||!Array.isArray(inp.pieces))throw new Error("Input phải có L, W và mảng pieces.");
  if(!out||!Array.isArray(out.placements))throw new Error("Output phải có mảng placements.");
  var rad={};
  var pieces=inp.pieces.map(function(p){if(num(p.radius))rad[String(p.id)]=p.radius;
    return {id:String(p.id),q:num(p.quantity)?p.quantity:1,a:validVerts(p.vertices)?area(p.vertices):(num(p.radius)?Math.PI*p.radius*p.radius:null)}});
  var pl=out.placements.map(function(q){
    var o={s:q.set_id,p:String(q.piece_id)};
    if(validVerts(q.vertices))o.v=q.vertices.map(function(p){return [p[0],p[1]]});
    else if(Array.isArray(q.center)&&num(q.center[0])&&num(q.center[1])){o.c=[q.center[0],q.center[1]];if(rad[o.p]!=null)o.r=rad[o.p]}
    else throw new Error("Placement không có vertices hợp lệ.");
    return o});
  return {L:inp.L,W:inp.W,pieces:pieces,pl:pl};
}
function niceBar(L){var t=L/6,p=Math.pow(10,Math.floor(Math.log10(t))),m=t/p;return (m>=5?5:m>=2?2:1)*p}
function render(d){
  state=d;selected=null;
  var svg=$("cloth");while(svg.firstChild)svg.removeChild(svg.firstChild);
  var L=d.L,W=d.W,pad=Math.max(L,W)*0.03;
  svg.setAttribute("viewBox",(-pad)+" "+(-pad)+" "+(L+2*pad)+" "+(W+2*pad+W*0.12));
  svg.appendChild(sv("rect",{x:0,y:0,width:L,height:W,fill:"#fff",stroke:"#0f172a","stroke-width":1.5,"vector-effect":"non-scaling-stroke"}));
  var ids=[],idx={};d.pl.forEach(function(q){var k=String(q.s);if(!(k in idx)){idx[k]=ids.length;ids.push(k)}});
  ids.sort(function(a,b){return (+a)-(+b)||(a<b?-1:1)});ids.forEach(function(k,i){idx[k]=i});
  var g=sv("g",{transform:"translate(0,"+W+") scale(1,-1)"});svg.appendChild(g);
  var used=0,bad=0;
  d.pl.forEach(function(q){
    var c=color(q.s,idx[String(q.s)]),e;
    if(q.v){e=sv("polygon",{points:q.v.map(function(p){return p[0]+","+p[1]}).join(" ")});used+=area(q.v)}
    else{e=sv("circle",{cx:q.c[0],cy:q.c[1],r:q.r||1});if(q.r)used+=Math.PI*q.r*q.r}
    e.setAttribute("fill",c);e.setAttribute("class","piece");e.setAttribute("data-set",String(q.s));
    var t=sv("title");t.textContent="Bộ "+q.s+" · "+q.p;e.appendChild(t);
    e.addEventListener("click",function(){choose(String(q.s))});g.appendChild(e)});
  /* scale bar + axes labels (text via textContent only) */
  var bar=niceBar(L),by=W+pad*1.2+W*0.04,fs=Math.max(L,W)*0.016;
  svg.appendChild(sv("line",{x1:0,y1:by,x2:bar,y2:by,stroke:"#0f172a","stroke-width":3,"vector-effect":"non-scaling-stroke"}));
  [0,bar].forEach(function(x){svg.appendChild(sv("line",{x1:x,y1:by-fs*.6,x2:x,y2:by+fs*.6,stroke:"#0f172a","stroke-width":2,"vector-effect":"non-scaling-stroke"}))});
  var tx=sv("text",{x:bar+fs,y:by+fs*.35,"font-size":fs,fill:"#0f172a"});tx.textContent=fmt(bar,0)+" mm";svg.appendChild(tx);
  var t2=sv("text",{x:L,y:by+fs*.35,"font-size":fs,fill:"#0f172a","text-anchor":"end"});t2.textContent="Khổ vải L × W = "+fmt(L,0)+" × "+fmt(W,0)+" mm";svg.appendChild(t2);
  /* metrics */
  var cloth=L*W,wa=cloth-used,n=ids.length,cards=$("cards");while(cards.firstChild)cards.removeChild(cards.firstChild);
  [["n (số bộ đầy đủ)",String(n)],["Số mảnh đã đặt",String(d.pl.length)],["Hiệu suất vải",fmt(used/cloth*100,2)+" %"],["WA (mm²)",fmt(wa,1)],["Diện tích dùng (mm²)",fmt(used,1)],["Khổ vải (mm²)",fmt(cloth,0)]].forEach(function(m){
    var c=el("div",{"class":"card"});c.appendChild(el("b",null,m[1]));c.appendChild(el("span",null,m[0]));cards.appendChild(c)});
  /* chips */
  var ch=$("chips");while(ch.firstChild)ch.removeChild(ch.firstChild);
  ids.forEach(function(k){var c=el("span",{"class":"chip","data-set":k},"Bộ "+k);c.style.background=color(k,idx[k]);c.addEventListener("click",function(){choose(k)});ch.appendChild(c)});
  /* quick checks */
  var cl=$("checks");while(cl.firstChild)cl.removeChild(cl.firstChild);
  var cnt={};d.pl.forEach(function(q){var key=q.s+"|"+q.p;cnt[key]=(cnt[key]||0)+1});
  var pid={};d.pieces.forEach(function(p){pid[p.id]=p});
  var cntOK=true,unk=0;d.pl.forEach(function(q){if(!pid[q.p])unk++});
  ids.forEach(function(k){d.pieces.forEach(function(p){if((cnt[k+"|"+p.id]||0)!==p.q)cntOK=false})});
  var areaBad=0;d.pl.forEach(function(q){var p=pid[q.p];if(p&&p.a!=null&&q.v&&Math.abs(area(q.v)-p.a)>Math.max(0.01,p.a*1e-3))areaBad++});
  var noR=0;d.pl.forEach(function(q){if(q.c&&!q.r)noR++});
  function li(ok,t){var x=el("li",null,(ok?"✓ ":"✗ ")+t);if(ok)x.className="ok";cl.appendChild(x)}
  li(unk===0,"Mọi piece_id trong output đều có trong input"+(unk?" ("+unk+" mảnh lạ)":""));
  li(cntOK,"Mỗi bộ chứa đúng số lượng (quantity) của từng loại mảnh");
  li(areaBad===0,"Diện tích mảnh đặt khớp diện tích gốc (sai số ≤ 0,1 % do làm tròn)"+(areaBad?" — "+areaBad+" mảnh lệch":""));
  li(noR===0,"Mọi mảnh tròn đều có bán kính trong input"+(noR?" ("+noR+" mảnh thiếu)":""));
  li(true,"WA = L·W − diện tích đã đặt = "+fmt(wa,1)+" mm² (n="+n+")");
  $("sel").textContent="";
}
function choose(k){
  selected=(selected===k)?null:k;
  var els=document.querySelectorAll(".piece");
  els.forEach(function(e){var on=selected===null||e.getAttribute("data-set")===selected;e.classList.toggle("dim",!on);e.classList.toggle("sel",selected!==null&&on)});
  document.querySelectorAll(".chip").forEach(function(c){c.classList.toggle("on",c.getAttribute("data-set")===selected)});
  if(selected===null){$("sel").textContent="";return}
  var ps=state.pl.filter(function(q){return String(q.s)===selected}),a=0;ps.forEach(function(q){if(q.v)a+=area(q.v)});
  $("sel").textContent="Bộ "+selected+": "+ps.length+" mảnh, diện tích "+fmt(a,1)+" mm² ("+fmt(a/(state.L*state.W)*100,2)+" % khổ vải).";
}
function msg(t,err){var m=$("msg");m.textContent=t||"";m.className=err?"err":""}
var loaded={inp:null,out:null};
function readFile(f,key){
  if(!f)return;if(f.size>200*1024*1024){msg("File quá lớn (>200 MB).",true);return}
  var r=new FileReader();
  r.onload=function(){try{loaded[key]=JSON.parse(String(r.result))}catch(e){loaded[key]=null;msg("Không phải JSON hợp lệ: "+f.name,true);return}
    msg("Đã đọc "+f.name+" ("+(key==="inp"?"input":"output")+").");tryRender()};
  r.onerror=function(){msg("Không đọc được file.",true)};r.readAsText(f);
}
function tryRender(){
  if(!loaded.inp||!loaded.out){msg((loaded.inp?"Đã có input, chọn thêm output.":"Đã có output, chọn thêm input."));return}
  try{render(fromRaw(loaded.inp,loaded.out));$("label").textContent="file cục bộ do bạn chọn";msg("Đã vẽ từ file cục bộ.")}catch(e){msg(e.message,true)}
}
$("fin").addEventListener("change",function(e){readFile(e.target.files[0],"inp")});
$("fout").addEventListener("change",function(e){readFile(e.target.files[0],"out")});
$("reset").addEventListener("click",function(){loaded={inp:null,out:null};$("fin").value="";$("fout").value="";render(DEFAULT);$("label").textContent="__LABEL__";msg("")});
$("clear").addEventListener("click",function(){if(selected)choose(selected)});
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&selected)choose(selected)});
render(DEFAULT);
</script></body></html>
'''

if __name__ == "__main__":
    main()
