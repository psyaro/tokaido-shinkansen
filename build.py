# -*- coding: utf-8 -*-
"""Build index.html with the dataset embedded inline (works on GitHub Pages)."""
import json

BASE = r"K:\scripts\2026\tokaido-shinkansen"
data = json.load(open(BASE + r"\data.json", encoding="utf-8"))

km = data["km"]
stations = data["stations"]                      # 東京..博多
# order by distance from Tokyo
stations = sorted(stations, key=lambda s: km[s])
data_js = json.dumps({"km": km, "eigyo": data["eigyo"],
                      "stations": stations, "pairs": data["pairs"],
                      "tokutei": data["tokutei"],
                      "tokutei_jiyu": data["tokutei_jiyu"]},
                     ensure_ascii=False, separators=(",", ":"))

HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>東海道・山陽新幹線 運賃・料金 計算</title>
<style>
  :root{
    --jr:#0a3d91; --jr2:#1a73e8; --bg:#f4f6fb; --card:#fff;
    --line:#dde3ee; --ink:#1d2433; --sub:#5b6577; --accent:#e8702a;
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:"Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif;
    background:var(--bg);color:var(--ink);line-height:1.6}
  header{background:linear-gradient(135deg,var(--jr),var(--jr2));color:#fff;
    padding:22px 16px;text-align:center}
  header h1{margin:0;font-size:1.25rem;letter-spacing:.02em}
  header p{margin:6px 0 0;font-size:.8rem;opacity:.9}
  .wrap{max-width:680px;margin:0 auto;padding:16px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;
    padding:18px;margin-bottom:16px;box-shadow:0 2px 8px rgba(20,40,90,.05)}
  .selects{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:end}
  label{display:block;font-size:.78rem;color:var(--sub);margin-bottom:5px;font-weight:600}
  select{width:100%;padding:11px 10px;font-size:1rem;border:1px solid var(--line);
    border-radius:9px;background:#fff;color:var(--ink);-webkit-appearance:none;appearance:none}
  select:focus{outline:none;border-color:var(--jr2);box-shadow:0 0 0 3px rgba(26,115,232,.15)}
  #swap{border:1px solid var(--line);background:#fff;border-radius:9px;height:44px;width:44px;
    font-size:1.1rem;cursor:pointer;color:var(--jr);transition:.15s}
  #swap:hover{background:#eef3ff}
  .navbtns{display:flex;gap:6px;margin-top:6px}
  .nav{flex:1;border:1px solid var(--line);background:#fff;border-radius:8px;padding:6px 0;
    font-size:.82rem;color:var(--jr);cursor:pointer;transition:.15s}
  .nav:hover{background:#eef3ff}
  .nav:disabled{color:#c2c8d4;cursor:default;background:#f7f8fb}
  .route{text-align:center;font-size:1.05rem;font-weight:700;margin:4px 0 14px}
  .route .arrow{color:var(--accent);margin:0 8px}
  .km{text-align:center;color:var(--sub);font-size:.9rem;margin-top:-8px;margin-bottom:14px}
  .km b{color:var(--jr);font-size:1.15rem}
  .rows{display:grid;gap:10px}
  .row{display:flex;justify-content:space-between;align-items:baseline;
    padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:#fafbfe}
  .row .name{font-size:.92rem}
  .row .name small{display:block;color:var(--sub);font-size:.72rem;font-weight:400}
  .row .name small.disc{color:#137333;margin-top:3px}
  .row .name small.disc b{color:#0b7a2e}
  .row .name small.add{color:#b5651d;margin-top:3px}
  .row .name small.same{color:var(--sub);margin-top:3px}
  .row .amt{text-align:right}
  .row .yen{font-size:1.35rem;font-weight:800;color:var(--jr)}
  .row .yen span{font-size:.8rem;font-weight:600;margin-left:2px}
  .per100{font-size:.7rem;color:var(--sub);margin-top:2px}
  .tokutei{background:#fff7f0;border:1px solid #f3d2bb;color:#b5651d;
    border-radius:10px;padding:10px 12px;margin-bottom:10px;font-size:.85rem;line-height:1.5}
  .tokutei b{color:var(--accent)}
  .splitbtn{width:100%;margin-top:14px;padding:13px;border:none;border-radius:10px;
    background:var(--jr);color:#fff;font-size:.92rem;font-weight:700;cursor:pointer;transition:.15s}
  .splitbtn:hover{background:var(--jr2)}
  .splitresult:not(:empty){margin-top:12px}
  .sp-card{border:1px solid var(--line);border-radius:10px;padding:12px 14px;
    font-size:.9rem;line-height:1.7;background:#fafbfe}
  .sp-card .sp-win{color:#137333}
  .sp-card .sp-win b{color:#0b7a2e}
  .sp-card .sp-none{color:var(--ink)}
  .sp-card .sp-note{color:var(--sub);font-size:.74rem;margin-top:8px;line-height:1.5}
  .giribtn{background:var(--accent)}
  .giribtn:hover{background:#cf6a2a}
  .gr-card{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#fafbfe;font-size:.86rem}
  .gr-title{font-weight:700;color:var(--jr);margin-bottom:8px}
  .gr-list{margin:0;padding-left:1.5em}
  .gr-list li{margin-bottom:7px;line-height:1.5}
  .gr-list .gr-rem{color:var(--accent);font-weight:700}
  .gr-list .gr-fare{color:var(--sub);font-size:.78rem}
  .gr-note{color:var(--sub);font-size:.74rem;margin-top:8px;line-height:1.5}
  .row.hi{background:#fff7f0;border-color:#f3d2bb}
  .row.hi .yen{color:var(--accent)}
  .total{display:flex;justify-content:space-between;align-items:baseline;
    margin-top:12px;padding:14px;border-radius:10px;
    background:linear-gradient(135deg,var(--jr),var(--jr2));color:#fff}
  .total .yen{font-size:1.6rem;font-weight:800}
  .muted{color:#9aa3b2}
  .notes{font-size:.76rem;color:var(--sub)}
  .notes h2{font-size:.85rem;color:var(--ink);margin:0 0 8px}
  .notes ul{margin:0;padding-left:1.1em}
  .notes li{margin-bottom:4px}
  footer{text-align:center;font-size:.72rem;color:#9aa3b2;padding:10px 16px 30px}
  @media(max-width:480px){.row .yen{font-size:1.2rem}}
</style>
</head>
<body>
<header>
  <h1>東海道・山陽新幹線&nbsp;運賃・特急料金 計算</h1>
  <p>東京〜博多 ／ キロ程・自由席特急料金などを計算</p>
</header>
<div class="wrap">
  <div class="card">
    <div class="selects">
      <div>
        <label for="from">出発駅</label>
        <select id="from"></select>
        <div class="navbtns">
          <button type="button" class="nav" data-sel="from" data-dir="-1">‹ 前</button>
          <button type="button" class="nav" data-sel="from" data-dir="1">次 ›</button>
        </div>
      </div>
      <button id="swap" title="入れ替え">⇄</button>
      <div>
        <label for="to">到着駅</label>
        <select id="to"></select>
        <div class="navbtns">
          <button type="button" class="nav" data-sel="to" data-dir="-1">‹ 前</button>
          <button type="button" class="nav" data-sel="to" data-dir="1">次 ›</button>
        </div>
      </div>
    </div>
  </div>

  <div class="card" id="result">
    <div class="route"><span id="rfrom"></span><span class="arrow">→</span><span id="rto"></span></div>
    <div class="km">キロ程（実キロ） <b id="kmval"></b> km<span id="eigyoval"></span></div>
    <div class="rows" id="rows"></div>
    <div class="total">
      <div class="name">運賃＋自由席特急料金</div>
      <div><span class="yen" id="total"></span></div>
    </div>
    <button type="button" id="splitbtn" class="splitbtn">🎫 特急券を分割すると安くなるか調べる</button>
    <div id="splitresult" class="splitresult"></div>
    <button type="button" id="giribtn" class="splitbtn giribtn">🏆 この区間内のギリギリ王ランキング</button>
    <div id="giriresult" class="splitresult"></div>
  </div>

  <div class="card notes">
    <h2>ご利用にあたって</h2>
    <ul>
      <li><b>指定席特急料金</b>は<b>通常期</b>の額です。閑散期は200円引き、繁忙期は200円増し、最繁忙期は400円増しになります。</li>
      <li><b>自由席特急料金</b>は指定席特急料金（通常期）の<b>530円引き</b>で、通年同額です。</li>
      <li>上記は<b>基準額</b>です。【のぞみ】【みずほ】利用時は別途加算料金が、東京・品川〜新横浜などの一部区間では特定特急料金（上記より割安）が設定される場合があります。</li>
      <li><b>キロ程（実キロ）</b>は新幹線の実際の距離、<b>営業キロ</b>は運賃・料金計算に使う距離です（東海道・山陽新幹線では在来線換算のため実キロより長くなります）。</li>
      <li>各料金の下の<b>「○○円/100km」</b>は、営業キロ100kmあたりに換算した単価です（料金 ÷ 営業キロ × 100）。短距離ほど割高、長距離ほど割安になる傾向が分かります。</li>
      <li><b>🚩 特定特急料金が設定されている区間</b>では、その旨を表示します。これらの区間は実際の料金が上記の基準額より割安に設定されている場合があります（短距離区間の自由席や、山陽・名阪間などの競争区間）。</li>
      <li><b>「特急券を分割すると安くなるか調べる」</b>ボタンで、途中駅で特急券を分けて買った場合の最安額を全パターン探索し、通しの料金と比較します。自由席は<b>特定特急料金区間を990円</b>とみなして計算するため、ハブ駅の両側がともに特定区間になる区間（例：豊橋〜岐阜羽島を名古屋で分割）などで安くなる場合があります。</li>
      <li>こども（小児）は運賃・特急料金とも半額（10円未満切り捨て）です。</li>
    </ul>
    <p class="muted" style="margin-top:10px">指定席特急料金は東海旅客鉄道株式会社 旅客営業規則「別表第2号ツ 新幹線指定席特急料金」に基づきます。実際の発売額と異なる場合があります。ご利用前に各社の公式情報をご確認ください。</p>
  </div>
</div>
<footer>東海道・山陽新幹線 運賃・料金計算ツール</footer>

<script>
const DATA = __DATA__;
const KM = DATA.km, EIGYO = DATA.eigyo, STATIONS = DATA.stations, PAIRS = DATA.pairs;
const TOKUTEI = new Set(DATA.tokutei);
const TOKUTEI_JIYU = new Set(DATA.tokutei_jiyu);
const TOKUTEI_JIYU_YEN = 990;  // 自由席特定特急料金とみなす額

function pair(a,b){ return PAIRS[a+"|"+b] || PAIRS[b+"|"+a] || null; }
function isTokutei(a,b){ return TOKUTEI.has(a+"|"+b) || TOKUTEI.has(b+"|"+a); }
function isTokuteiJiyu(a,b){ return TOKUTEI_JIYU.has(a+"|"+b) || TOKUTEI_JIYU.has(b+"|"+a); }
function yen(n){ return n==null ? null : n.toLocaleString("ja-JP"); }

const selFrom = document.getElementById("from");
const selTo   = document.getElementById("to");

STATIONS.forEach((s,i)=>{
  selFrom.add(new Option(s,s));
  selTo.add(new Option(s,s));
});
selFrom.selectedIndex = 0;
selTo.selectedIndex = STATIONS.indexOf("新大阪")>=0 ? STATIONS.indexOf("新大阪") : STATIONS.length-1;

function rowHTML(name, sub, val, hi, eigyo){
  const cls = hi ? "row hi" : "row";
  let v, per="";
  if(val==null){
    v = '<span class="yen muted">—</span>';
  }else{
    v = '<span class="yen">'+yen(val)+'<span>円</span></span>';
    const p = Math.round(val/eigyo*100);
    per = '<div class="per100">'+yen(p)+'円/100km</div>';
  }
  return '<div class="'+cls+'"><div class="name">'+name+
    (sub?'<small>'+sub+'</small>':'')+'</div><div class="amt">'+v+per+'</div></div>';
}

function calc(){
  const a = selFrom.value, b = selTo.value;
  document.getElementById("rfrom").textContent = a;
  document.getElementById("rto").textContent = b;

  document.getElementById("splitresult").innerHTML = "";
  document.getElementById("giriresult").innerHTML = "";
  if(a===b){
    document.getElementById("kmval").textContent = "0.0";
    document.getElementById("eigyoval").textContent = "";
    document.getElementById("rows").innerHTML =
      '<div class="row"><div class="name">同じ駅が選択されています</div></div>';
    document.getElementById("total").textContent = "—";
    return;
  }

  const dist  = Math.abs(KM[a]-KM[b]);            // 実キロ（表示用）
  const eigyo = Math.abs(EIGYO[a]-EIGYO[b]);      // 営業キロ（料金計算用）
  document.getElementById("kmval").textContent = dist.toFixed(1);
  document.getElementById("eigyoval").innerHTML =
    '　／　営業キロ <b>'+eigyo.toFixed(1)+'</b> km';

  const d = pair(a,b);
  let html = "";
  if(!d){
    html = '<div class="row"><div class="name">この区間のデータがありません</div></div>';
    document.getElementById("rows").innerHTML = html;
    document.getElementById("total").textContent = "—";
    return;
  }

  if(isTokutei(a,b)){
    html += '<div class="tokutei">🚩 この区間は<b>特定特急料金</b>が設定されています'+
            '（実際の料金は上記の基準額より割安な場合があります）。</div>';
  }
  html += rowHTML("運賃", "乗車券", d.unchin, false, eigyo);
  html += rowHTML("自由席特急料金", "指定席特急料金 − 530円", d.jiyu, true, eigyo);
  html += rowHTML("指定席特急料金", "通常期", d.shitei, false, eigyo);
  document.getElementById("rows").innerHTML = html;

  const total = (d.unchin||0) + (d.jiyu||0);
  document.getElementById("total").innerHTML = yen(total)+'<span style="font-size:.9rem">円</span>';
}

// 特急料金。自由席は特定区間を990円とみなす（分割判定用）。
function fareShitei(a,b){ const p = pair(a,b); return p ? p.shitei : null; }
function fareJiyu(a,b){
  const p = pair(a,b); if(!p) return null;
  return isTokuteiJiyu(a,b) ? TOKUTEI_JIYU_YEN : p.jiyu;
}
// 区間内のすべての分割の組合せから、特急料金が最安になる買い方を探索（動的計画法）
function bestSplit(a, b, fareFn){
  const i = STATIONS.indexOf(a), j = STATIONS.indexOf(b);
  const lo = Math.min(i,j), hi = Math.max(i,j), N = hi - lo;
  const cost = Array(N+1).fill(Infinity), prev = Array(N+1).fill(-1);
  cost[0] = 0;
  for(let k=1;k<=N;k++) for(let m=0;m<k;m++){
    const f = fareFn(STATIONS[lo+m], STATIONS[lo+k]);
    if(f==null) continue;
    if(cost[m] + f < cost[k]){ cost[k] = cost[m] + f; prev[k] = m; }
  }
  const pts = []; let k = N;
  while(k>0){ pts.unshift(STATIONS[lo+k]); k = prev[k]; }
  pts.unshift(STATIONS[lo]);
  return { total: cost[N], stations: pts };
}
function splitLine(fareFn, label){
  const a = selFrom.value, b = selTo.value;
  const th = fareFn(a,b);
  const bs = bestSplit(a, b, fareFn);
  if(bs.total < th){
    return '<div class="sp-win"><b>'+label+'</b>：通し '+yen(th)+'円 → <b>'+yen(bs.total)+
      '円</b><br>　'+bs.stations.join("→")+' で分割すると <b>'+yen(th-bs.total)+'円 おトク</b></div>';
  }
  return '<div class="sp-none"><b>'+label+'</b>：通し <b>'+yen(th)+'円</b> が最安（分割しても安くなりません）</div>';
}
function checkSplit(){
  const a = selFrom.value, b = selTo.value;
  const box = document.getElementById("splitresult");
  if(a===b){ box.innerHTML = ""; return; }
  box.innerHTML = '<div class="sp-card">' +
    splitLine(fareJiyu,"自由席特急料金") +
    splitLine(fareShitei,"指定席特急料金") +
    '<div class="sp-note">※ 自由席は特定特急料金区間を990円とみなして計算しています' +
    '（それ以外は指定席−530円）。指定席は公式の指定席特急料金で計算。' +
    '乗車券（運賃）の分割は対象外です。</div></div>';
}

// 検索区間内の全サブ区間を、料金帯境界（100km刻み）への近さでランキング
function girigiriRanking(){
  const a = selFrom.value, b = selTo.value;
  const box = document.getElementById("giriresult");
  const i = STATIONS.indexOf(a), j = STATIONS.indexOf(b);
  const lo = Math.min(i,j), hi = Math.max(i,j);
  if(hi - lo < 1){
    box.innerHTML = '<div class="gr-card">区間が短すぎます。2駅以上離れた区間を選んでください。</div>';
    return;
  }
  const rows = [];
  for(let x=lo;x<hi;x++) for(let y=x+1;y<=hi;y++){
    const sa = STATIONS[x], sb = STATIONS[y], p = pair(sa,sb);
    if(!p || p.jiyu==null) continue;
    const ek = Math.abs(EIGYO[sa]-EIGYO[sb]);
    const upper = Math.ceil(ek/100 - 1e-9) * 100;  // 直近上の100km境界
    rows.push({sa, sb, ek, upper, rem: upper-ek, jiyu: p.jiyu, per: p.jiyu/ek*100});
  }
  rows.sort((p,q)=> p.rem - q.rem || q.ek - p.ek);
  let h = '<div class="gr-card"><div class="gr-title">'+a+'→'+b+
    ' 内のギリギリ王（料金帯の境界に近い順）</div><ol class="gr-list">';
  rows.slice(0,10).forEach(r=>{
    h += '<li><b>'+r.sa+'→'+r.sb+'</b> '+r.ek.toFixed(1)+'km　'+
      '<span class="gr-rem">あと'+r.rem.toFixed(1)+'km（〜'+r.upper+'帯）</span>　'+
      '<span class="gr-fare">自由'+yen(r.jiyu)+'円／'+Math.round(r.per)+'円/100km</span></li>';
  });
  h += '</ol><div class="gr-note">※ 営業キロが100km刻みの料金帯境界にどれだけ近いか（あと○km）でランキング。' +
    '境界の直前ほど、同じ料金で長く乗れてコスパが良い区間です。</div></div>';
  box.innerHTML = h;
}

function updateNav(){
  document.querySelectorAll(".nav").forEach(btn=>{
    const sel = btn.dataset.sel==="from" ? selFrom : selTo;
    const next = sel.selectedIndex + parseInt(btn.dataset.dir,10);
    btn.disabled = next < 0 || next >= STATIONS.length;
  });
}
function run(){ calc(); updateNav(); }

selFrom.addEventListener("change", run);
selTo.addEventListener("change", run);
document.getElementById("swap").addEventListener("click", ()=>{
  const t = selFrom.value; selFrom.value = selTo.value; selTo.value = t; run();
});
document.querySelectorAll(".nav").forEach(btn=>{
  btn.addEventListener("click", ()=>{
    const sel = btn.dataset.sel==="from" ? selFrom : selTo;
    const next = sel.selectedIndex + parseInt(btn.dataset.dir,10);
    if(next>=0 && next<STATIONS.length){ sel.selectedIndex = next; run(); }
  });
});
document.getElementById("splitbtn").addEventListener("click", checkSplit);
document.getElementById("giribtn").addEventListener("click", girigiriRanking);
run();
</script>
</body>
</html>
"""

out = HTML.replace("__DATA__", data_js)
open(BASE + r"\index.html", "w", encoding="utf-8").write(out)
print("wrote index.html", len(out), "bytes;", len(stations), "stations")
