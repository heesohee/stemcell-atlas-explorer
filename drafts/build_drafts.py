"""Explorer 화면 **초안**을 정적 HTML 한 장으로 만든다.

실행: python3 drafts/build_drafts.py [--ai ../stemcell-atlas-ai]
출력: drafts/explorer_draft.html

왜 정적 HTML 인가:
    Data Contract 가 아직 0.1.0-draft 다. 계약이 확정되기 전에 Next.js 로 만들면
    계약이 바뀔 때마다 다시 만들게 된다 (ADR-005 · ADR-006).
    초안의 목적은 **어떤 산출물이 필요한지 일찍 드러내는 것**이다.
    화면을 그려 보면 계약에 무엇이 빠졌는지 보인다.

데이터:
    실제로 있는 것은 stemcell-atlas-ai 에서 직접 읽는다 (아직 계약 산출물이 없으므로
    임시로 원본 CSV 를 읽는다 — 계약이 서면 manifest 기반으로 바꾼다).
    없는 것은 **합성 데이터**로 채우고 화면에 그렇게 표시한다.
"""
import argparse
import json
import math
import pathlib
import random

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent


def load(ai: pathlib.Path):
    """실제 데이터. 없는 것은 None 으로 둔다 — 화면에서 '없음'으로 표시한다."""
    d = {}

    def rd(p, **kw):
        fp = ai / p
        return pd.read_csv(fp, **kw) if fp.exists() else None

    d["datasets"] = rd("data/metadata/datasets.csv")
    d["papers"] = rd("data/metadata/papers.csv")
    d["conditions"] = rd("data/metadata/conditions.csv")
    d["markers"] = rd("knowledge_base/relations/celltype_markers.csv")
    d["pathway_map"] = rd("knowledge_base/mappings/pathway_map.csv")
    d["pathway_delta"] = rd("results/dataset/pathway_delta.csv")
    d["deg"] = rd("results/deg/summary.csv")
    d["criteria"] = rd("results/decon/criteria_check.csv")
    d["class"] = {fp.name.replace("_class.csv", ""): pd.read_csv(fp, index_col=0)
                  for fp in sorted((ai / "results/decon").glob("*_class.csv"))} \
        if (ai / "results/decon").is_dir() else {}
    t00 = ai / "experiments/T00_baseline/results/summary.json"
    d["t00"] = json.loads(t00.read_text()) if t00.exists() else None
    d["t00_per"] = rd("experiments/T00_baseline/results/per_condition_class.csv")
    return d


def synth_umap(d, seed=0):
    """합성 UMAP. **실제 좌표가 아니다** — 화면 구성을 보려고 만든 가짜다.

    실제 조성(results/decon/*_class.csv)을 비율로 써서 class 별 세포 수만 맞춘다.
    좌표 자체는 class 마다 다른 중심 주위의 가우시안이다.
    """
    rng = random.Random(seed)
    centers = {"stem_progenitor": (-2.2, 1.6), "proliferating": (-0.4, 2.6),
               "transitional": (1.0, 0.4), "differentiated": (2.4, -1.6),
               "unassigned": (0.0, -2.6)}
    pts = []
    for key, df in d["class"].items():
        # 데이터셋마다 샘플 6개까지만 — 초안이라 점 수를 줄여 파일을 가볍게 둔다
        for sample in list(df.columns)[:6]:
            for cls_, frac in df[sample].items():
                n = int(round(frac * 55))
                cx, cy = centers.get(cls_, (0, 0))
                for _ in range(n):
                    pts.append({"x": round(cx + rng.gauss(0, 0.55), 2),
                                "y": round(cy + rng.gauss(0, 0.55), 2),
                                "c": cls_, "s": sample, "d": key})
    return pts


def synth_expression(d, seed=1):
    """합성 유전자 발현. **가짜다.** 실제 발현 행렬은 아직 산출물로 없다."""
    rng = random.Random(seed)
    genes = ["SFTPC", "TFF1", "MKI67", "SOX9", "TNNT2", "ATP4B", "LGR5", "AGER"]
    samples = []
    if d["conditions"] is not None:
        samples = list(d["conditions"]["sample_id"].astype(str))[:24]
    return {"genes": genes,
            "samples": samples,
            "values": {g: [round(max(0, rng.gauss(3, 2)), 2) for _ in samples] for g in genes}}


def synth_trajectory(seed=2):
    """합성 pseudotime. **가짜다.**"""
    rng = random.Random(seed)
    out = []
    for i in range(160):
        t = i / 159
        out.append({"t": round(t, 3),
                    "stem": round(max(0, 1 - t * 1.3 + rng.gauss(0, .06)), 3),
                    "trans": round(max(0, 1 - abs(t - .5) * 2.4 + rng.gauss(0, .06)), 3),
                    "diff": round(max(0, t * 1.2 - .15 + rng.gauss(0, .06)), 3)})
    return out


SCREENS = [
    ("dataset",   "Dataset Explorer",           "real"),
    ("quality",   "Data Quality Explorer",      "real"),
    ("knowledge", "Knowledge Explorer",         "real"),
    ("atlas",     "Cell Atlas",                 "synth"),
    ("expr",      "Gene Expression Explorer",   "synth"),
    ("fate",      "Cell Fate Explorer",         "synth"),
    ("pathway",   "Pathway Explorer",           "real"),
    ("mlexp",     "ML Experiment Explorer",     "real"),
    ("model",     "Model Performance Explorer", "real"),
    ("reports",   "Research Reports",           "real"),
]

CSS = """
*{box-sizing:border-box}
:root{color-scheme:light only;--bd:#e2e8f0;--mut:#64748b;--ink:#0f172a;--ac:#1e40af;
--sp:#7c3aed;--pr:#0891b2;--tr:#d97706;--df:#059669;--un:#94a3b8;--warn:#b45309}
html,body{margin:0;background:#fff;color:var(--ink);
font:14px/1.55 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Segoe UI",sans-serif}
.wrap{display:flex;min-height:100vh}
nav{width:232px;flex:none;border-right:1px solid var(--bd);padding:18px 0;position:sticky;top:0;height:100vh;overflow:auto}
nav h1{font-size:15px;margin:0 18px 4px;letter-spacing:-.2px}
nav .sl{font-size:11px;color:var(--mut);margin:0 18px 16px}
nav a{display:block;padding:7px 18px;color:var(--ink);text-decoration:none;font-size:13px;border-left:2px solid transparent}
nav a:hover{background:#f8fafc}
nav a.on{border-left-color:var(--ac);background:#eff6ff;color:var(--ac);font-weight:600}
nav .tag{float:right;font-size:9px;padding:1px 5px;border-radius:7px;background:#fef3c7;color:var(--warn);font-weight:600}
main{flex:1;padding:26px 32px;max-width:1180px}
section{display:none}section.on{display:block}
h2{font-size:21px;margin:0 0 4px;letter-spacing:-.3px}
.sub{color:var(--mut);font-size:13px;margin:0 0 18px}
.banner{background:#fffbeb;border:1px solid #fde68a;color:#78350f;padding:9px 13px;border-radius:7px;
font-size:12.5px;margin:0 0 18px}
.banner b{color:#92400e}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px;margin-bottom:20px}
.tile{border:1px solid var(--bd);border-radius:8px;padding:11px 13px}
.tile .n{font-size:21px;font-weight:650;letter-spacing:-.5px}
.tile .l{font-size:11px;color:var(--mut);margin-top:1px}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th,td{border-bottom:1px solid var(--bd);padding:6px 9px;text-align:left;vertical-align:top}
th{background:#f8fafc;font-weight:600;font-size:11.5px;color:var(--mut);position:sticky;top:0;cursor:pointer;user-select:none}
th:hover{color:var(--ink)}
tbody tr:hover{background:#f8fafc}
.scroll{max-height:460px;overflow:auto;border:1px solid var(--bd);border-radius:8px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}
select,input{font:inherit;font-size:12.5px;padding:4px 8px;border:1px solid var(--bd);border-radius:6px;background:#fff}
.pill{display:inline-block;font-size:10.5px;padding:1px 7px;border-radius:9px;background:#f1f5f9;color:var(--mut)}
.pill.ok{background:#dcfce7;color:#166534}.pill.no{background:#fee2e2;color:#991b1b}
.bar{height:9px;border-radius:5px;background:#e2e8f0;overflow:hidden;display:flex}
.bar i{display:block;height:100%}
.sp{background:var(--sp)}.pr{background:var(--pr)}.tr{background:var(--tr)}.df{background:var(--df)}.un{background:var(--un)}
.lg{display:flex;gap:13px;font-size:11.5px;color:var(--mut);margin:7px 0 15px;flex-wrap:wrap}
.lg b{width:9px;height:9px;border-radius:3px;display:inline-block;margin-right:4px;vertical-align:-1px}
.two{display:grid;grid-template-columns:1fr 300px;gap:20px;align-items:start}
.card{border:1px solid var(--bd);border-radius:8px;padding:14px}
.card h3{margin:0 0 9px;font-size:13.5px}
.mut{color:var(--mut)}
.hbar{display:flex;align-items:center;gap:8px;margin:3px 0;font-size:12px}
.hbar .nm{width:150px;flex:none;text-align:right;color:var(--mut)}
.hbar .tk{flex:1;height:14px;background:#f1f5f9;border-radius:4px;overflow:hidden}
.hbar .tk i{display:block;height:100%;background:var(--ac)}
.hbar .vl{width:62px;flex:none;font-variant-numeric:tabular-nums;font-size:11.5px}
svg{display:block}
.empty{border:1px dashed var(--bd);border-radius:8px;padding:28px;text-align:center;color:var(--mut);font-size:13px}
code{background:#f1f5f9;padding:1px 5px;border-radius:4px;font-size:11.5px}

.paper{border:1px solid #e3e6ea;border-radius:10px;padding:14px 16px;margin-bottom:12px;background:#fff}
.paper-h{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;
         border-bottom:1px solid #eef0f3;padding-bottom:10px;margin-bottom:10px}
.paper-t{font-weight:600;font-size:14.5px;color:#14223a;text-decoration:none;line-height:1.4}
.paper-t:hover{text-decoration:underline}
.paper-s{display:grid;grid-template-columns:52px 1fr;gap:7px 14px;margin:0;font-size:13px}
.paper-s dt{font-weight:600;color:#43506a;text-align:right}
.paper-s dd{margin:0;line-height:1.62;color:#2d3748}
"""

JS = """
function show(id){
  document.querySelectorAll('section').forEach(s=>s.classList.toggle('on',s.id===id));
  document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.dataset.s===id));
  location.hash=id;
}
function sortTable(th){
  const t=th.closest('table'),i=[...th.parentNode.children].indexOf(th);
  const dir=th.dataset.d==='1'?-1:1;
  [...t.tBodies[0].rows].sort((a,b)=>{
    const x=a.cells[i].dataset.v??a.cells[i].innerText, y=b.cells[i].dataset.v??b.cells[i].innerText;
    const nx=parseFloat(x),ny=parseFloat(y);
    return (isNaN(nx)||isNaN(ny)) ? dir*String(x).localeCompare(String(y),'ko') : dir*(nx-ny);
  }).forEach(r=>t.tBodies[0].appendChild(r));
  [...t.tHead.rows[0].cells].forEach(c=>c.dataset.d='');
  th.dataset.d=dir===1?'1':'';
}
function filterDS(){
  const q=(document.getElementById('q').value||'').toLowerCase();
  const sel=id=>document.getElementById(id).value;
  const f={tissue:sel('f_tissue'),modality:sel('f_mod'),species:sel('f_sp'),priority:sel('f_pri')};
  let n=0;
  document.querySelectorAll('#tb_ds tr').forEach(r=>{
    let ok=r.innerText.toLowerCase().includes(q);
    for(const k in f) if(ok&&f[k]&&r.dataset[k]!==f[k]) ok=false;
    r.style.display=ok?'':'none'; if(ok)n++;
  });
  document.getElementById('n_ds').textContent=n;
}
window.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('th').forEach(th=>th.onclick=()=>sortTable(th));
  show(location.hash.slice(1)||'dataset');
});
"""


def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if x is not None and str(x) != "nan" else "")


def tiles(items):
    return ('<div class="tiles">' +
            "".join(f'<div class="tile"><div class="n">{n}</div><div class="l">{l}</div></div>'
                    for n, l in items) + "</div>")


def table(df, cols=None, rowattr=None, tbid=None, limit=None):
    if df is None or len(df) == 0:
        return '<div class="empty">데이터 없음</div>'
    cols = cols or list(df.columns)
    rows = df.head(limit) if limit else df
    h = "".join(f"<th>{esc(c)}</th>" for c in cols)
    body = []
    for _, r in rows.iterrows():
        at = rowattr(r) if rowattr else ""
        body.append(f"<tr {at}>" + "".join(f"<td>{esc(r.get(c))}</td>" for c in cols) + "</tr>")
    tb = f' id="{tbid}"' if tbid else ""
    return (f'<div class="scroll"><table><thead><tr>{h}</tr></thead>'
            f'<tbody{tb}>' + "".join(body) + "</tbody></table></div>")


def classbar(series):
    order = [("stem_progenitor", "sp"), ("proliferating", "pr"), ("transitional", "tr"),
             ("differentiated", "df"), ("unassigned", "un")]
    seg = "".join(f'<i class="{c}" style="width:{float(series.get(k,0))*100:.1f}%"></i>'
                  for k, c in order if float(series.get(k, 0)) > 0)
    return f'<div class="bar">{seg}</div>'


LEGEND = ('<div class="lg">'
          '<span><b class="sp"></b>stem_progenitor</span><span><b class="pr"></b>proliferating</span>'
          '<span><b class="tr"></b>transitional</span><span><b class="df"></b>differentiated</span>'
          '<span><b class="un"></b>unassigned</span></div>')

SYNTH_BANNER = ('<div class="banner">⚠ <b>합성 데이터(Synthetic Demo Data)</b>입니다 — '
                '실제 연구 결과가 아닙니다. 화면 구성을 보려고 만든 가짜 값이고, '
                '계약 산출물이 생기면 교체합니다. '
                '<code>manifest.is_synthetic = true</code></div>')


def scatter(pts, w=560, h=400):
    if not pts:
        return '<div class="empty">좌표 없음</div>'
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sx = lambda v: 30 + (v - x0) / (x1 - x0 or 1) * (w - 50)
    sy = lambda v: h - 30 - (v - y0) / (y1 - y0 or 1) * (h - 50)
    col = {"stem_progenitor": "#7c3aed", "proliferating": "#0891b2", "transitional": "#d97706",
           "differentiated": "#059669", "unassigned": "#94a3b8"}
    dots = "".join(f'<circle cx="{sx(p["x"]):.1f}" cy="{sy(p["y"]):.1f}" r="2.1" '
                   f'fill="{col.get(p["c"], "#999")}" opacity=".62"><title>{esc(p["d"])} / '
                   f'{esc(p["s"])} · {esc(p["c"])}</title></circle>' for p in pts)
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">'
            f'<rect x="28" y="12" width="{w-48}" height="{h-42}" fill="#fcfcfd" stroke="#e2e8f0"/>'
            f'{dots}<text x="{w/2}" y="{h-6}" font-size="11" fill="#64748b" text-anchor="middle">'
            f'UMAP-1 (합성)</text></svg>')


def heatmap(ex, w=640):
    g, s, v = ex["genes"], ex["samples"], ex["values"]
    if not s:
        return '<div class="empty">샘플 없음</div>'
    cw, ch = max(10, (w - 120) / len(s)), 22
    h = len(g) * ch + 40
    mx = max(max(v[x]) for x in g) or 1
    cells, labels = [], []
    for i, gene in enumerate(g):
        labels.append(f'<text x="112" y="{i*ch+ch*0.68+12}" font-size="10.5" fill="#0f172a" '
                      f'text-anchor="end">{gene}</text>')
        for j, smp in enumerate(s):
            a = v[gene][j] / mx
            cells.append(f'<rect x="{120+j*cw:.1f}" y="{i*ch+12}" width="{cw-1:.1f}" height="{ch-2}" '
                         f'fill="#1e40af" opacity="{0.08+a*0.85:.2f}">'
                         f'<title>{gene} / {esc(smp)} = {v[gene][j]}</title></rect>')
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">'
            + "".join(labels) + "".join(cells) +
            f'<text x="120" y="{h-8}" font-size="10.5" fill="#64748b">샘플 {len(s)}개 (합성 값)</text></svg>')


def lines(tr, w=560, h=300):
    sx = lambda t: 36 + t * (w - 56)
    sy = lambda v: h - 28 - v * (h - 48)
    out = []
    for key, c, nm in [("stem", "#7c3aed", "stem_progenitor"), ("trans", "#d97706", "transitional"),
                       ("diff", "#059669", "differentiated")]:
        d = " ".join(f'{"M" if i==0 else "L"}{sx(p["t"]):.1f},{sy(p[key]):.1f}'
                     for i, p in enumerate(tr))
        out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.8"/>')
        out.append(f'<text x="{w-8}" y="{sy(tr[-1][key]):.1f}" font-size="10" fill="{c}" '
                   f'text-anchor="end">{nm}</text>')
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px">'
            f'<rect x="34" y="10" width="{w-50}" height="{h-40}" fill="#fcfcfd" stroke="#e2e8f0"/>'
            + "".join(out) +
            f'<text x="{w/2}" y="{h-6}" font-size="11" fill="#64748b" text-anchor="middle">'
            f'pseudotime (합성)</text></svg>')


def paper_index(d):
    """dataset_id -> 논문 행. papers.csv 는 한 논문이 여러 데이터셋을 가질 수 있다."""
    p = d.get("papers")
    if p is None:
        return {}
    idx = {}
    for r in p.itertuples():
        for ds in str(r.dataset_ids).split(";"):
            idx[ds.strip()] = r
    return idx


def paper_cards(d):
    """출처 논문 카드. 요약은 초록을 읽고 직접 쓴 것이고, 원문은 DOI 로 간다."""
    p = d.get("papers")
    if p is None:
        return '<div class="empty">papers.csv 없음</div>'
    out = []
    for r in p.itertuples():
        dss = " ".join(f'<span class="pill">{esc(x.strip())}</span>'
                       for x in str(r.dataset_ids).split(";"))
        out.append(f"""
<div class="paper">
  <div class="paper-h">
    <div>
      <a class="paper-t" href="{esc(r.url)}" target="_blank" rel="noopener">{esc(r.title)}</a>
      <div class="mut" style="font-size:12px;margin-top:3px">
        {esc(r.authors)} · <i>{esc(r.journal)}</i> {esc(r.year)}
        · <a href="{esc(r.url)}" target="_blank" rel="noopener">doi:{esc(r.doi)}</a>
        · PMID {esc(r.pmid)}
      </div>
    </div>
    <div>{dss}</div>
  </div>
  <dl class="paper-s">
    <dt>데이터</dt><dd>{esc(r.summary_data)}</dd>
    <dt>실험</dt><dd>{esc(r.summary_experiment)}</dd>
    <dt>결과</dt><dd>{esc(r.summary_result)}</dd>
  </dl>
</div>""")
    return "\n".join(out)


def sc_dataset(d):
    ds = d["datasets"]
    if ds is None:
        return '<div class="empty">datasets.csv 없음</div>'
    cond = d["conditions"]
    curated = set(cond["dataset_id"].astype(str)) if cond is not None else set()
    labelled = {k.split("_")[0] for k in d["class"]}
    ds = ds.copy()
    ds["상태"] = ["조성 라벨" if r.id in labelled else "조건 큐레이션" if r.id in curated
                else "카탈로그만" for r in ds.itertuples()]
    opts = lambda c: "".join(f'<option value="{esc(v)}">{esc(v)}</option>'
                             for v in sorted(ds[c].dropna().astype(str).unique()))
    pidx = paper_index(d)
    ds["출처 논문"] = [f"{pidx[r.id].journal} {pidx[r.id].year}" if r.id in pidx else ""
                    for r in ds.itertuples()]
    cols = ["id", "tissue", "species", "stem_cell_source", "culture_type", "modality",
            "scale", "accession", "priority", "상태", "출처 논문"]
    return f"""
{tiles([(len(ds), "데이터셋"), (ds.tissue.nunique(), "조직"),
        (len(curated), "조건 큐레이션"), (len(labelled), "조성 라벨"),
        (len(pidx), "논문 확인")])}
<div class="chips">
  <input id="q" placeholder="검색…" oninput="filterDS()" style="width:180px">
  <select id="f_tissue" onchange="filterDS()"><option value="">조직 전체</option>{opts('tissue')}</select>
  <select id="f_mod" onchange="filterDS()"><option value="">모달리티 전체</option>{opts('modality')}</select>
  <select id="f_sp" onchange="filterDS()"><option value="">종 전체</option>{opts('species')}</select>
  <select id="f_pri" onchange="filterDS()"><option value="">우선순위 전체</option>{opts('priority')}</select>
  <span class="pill"><b id="n_ds">{len(ds)}</b>개 표시</span>
</div>
{table(ds, cols, tbid="tb_ds",
       rowattr=lambda r: f'data-tissue="{esc(r.tissue)}" data-modality="{esc(r.modality)}" '
                         f'data-species="{esc(r.species)}" data-priority="{esc(r.priority)}"')}
<h3 style="margin-top:26px">출처 논문과 요약</h3>
<p class="mut" style="font-size:13px;margin:-4px 0 12px">
서지정보는 <b>PubMed</b> 에서 받아왔다. 요약은 초록을 읽고 직접 쓴 것이며 초록 원문이 아니다 —
원문은 DOI 링크로 간다. 내려받은 {len(pidx)} 개 데이터셋만 채워져 있다.</p>
{paper_cards(d)}
<p class="mut" style="font-size:12px;margin-top:14px">
계약이 서면 <code>dataset_catalog.parquet</code> 을 읽는다. 지금은 ai 저장소의 CSV 를 임시로 읽는다.</p>"""


def sc_quality(d):
    cond, crit = d["conditions"], d["criteria"]
    parts = []
    if cond is not None:
        n_ctrl = int(pd.to_numeric(cond.get("is_control"), errors="coerce").fillna(0).sum())
        parts.append(tiles([(len(cond), "큐레이션된 샘플"),
                            (cond.dataset_id.nunique(), "데이터셋"),
                            (n_ctrl, "대조군 샘플"),
                            (int(cond.isna().sum().sum()), "결측 칸")]))
    parts.append('<div class="card"><h3>주석 판정 기준 (사전 등록)</h3>'
                 '<p class="mut" style="font-size:12px;margin:0 0 10px">'
                 '값을 고치기 전에 적어 둔 기준이다. 통과하지 못하면 라벨을 쓰지 않는다.</p>')
    if crit is not None:
        rows = "".join(
            f'<tr><td><b>{esc(r["기준"])}</b></td><td>{esc(r["확인"])}</td>'
            f'<td>{esc(r["값"])}</td><td>'
            f'<span class="pill {"ok" if r["통과"]=="✅" else "no"}">'
            f'{"통과" if r["통과"]=="✅" else "실패"}</span></td></tr>'
            for _, r in crit.iterrows())
        npass = int((crit["통과"] == "✅").sum())
        parts.append(f'<table><thead><tr><th>기준</th><th>확인</th><th>값</th><th></th></tr></thead>'
                     f'<tbody>{rows}</tbody></table>'
                     f'<p style="margin:10px 0 0"><b>통과 {npass}/{len(crit)}</b> — '
                     f'{"라벨 사용 가능" if npass == len(crit) else "⚠ 라벨을 쓸 수 없다. 모델 Trial 보류."}</p>')
    else:
        parts.append('<div class="empty">criteria_check.csv 없음</div>')
    parts.append("</div>")
    if cond is not None:
        parts.append('<div class="card" style="margin-top:16px"><h3>결측이 많은 열</h3>')
        miss = cond.isna().sum().sort_values(ascending=False)
        miss = miss[miss > 0]
        parts.append("".join(
            f'<div class="hbar"><span class="nm">{esc(c)}</span>'
            f'<span class="tk"><i style="width:{v/len(cond)*100:.0f}%"></i></span>'
            f'<span class="vl">{v}/{len(cond)}</span></div>' for c, v in miss.items())
            or '<p class="mut">결측 없음</p>')
        parts.append("</div>")
    return "".join(parts)


def sc_knowledge(d):
    mk, pm = d["markers"], d["pathway_map"]
    parts = [tiles([(len(mk) if mk is not None else 0, "세포 유형"),
                    (mk.tissue.nunique() if mk is not None else 0, "조직"),
                    (len(pm) if pm is not None else 0, "배지 성분 매핑"),
                    (pm.pathway.nunique() if pm is not None else 0, "신호 경로"),
                    (0, "CL ID 매핑")])]
    parts.append('<div class="banner">온톨로지 매핑이 <b>아직 없다.</b> '
                 '세포 유형에 Cell Ontology ID 가 붙어 있지 않아 외부 데이터와 이어지지 않는다 — '
                 'AI-05 작업.</div>')
    parts.append('<div class="two"><div>')
    parts.append('<div class="card"><h3>세포 유형 → 추상 class (has_marker)</h3>')
    parts.append(table(mk, ["tissue", "celltype", "class", "markers"]) if mk is not None
                 else '<div class="empty">없음</div>')
    parts.append("</div></div><div>")
    parts.append('<div class="card"><h3>배지 성분 → 경로</h3>')
    if pm is not None:
        parts.append(table(pm, ["component", "pathway", "effect"], limit=40))
    parts.append("</div></div></div>")
    return "".join(parts)


def sc_atlas(d, pts):
    parts = [SYNTH_BANNER, '<div class="two"><div>', scatter(pts), LEGEND, "</div><div>"]
    parts.append('<div class="card"><h3>샘플별 실제 조성</h3>'
                 '<p class="mut" style="font-size:12px;margin:0 0 10px">'
                 '이 막대는 <b>실제 값</b>이다 (<code>results/decon/*_class.csv</code>). '
                 '왼쪽 산점도만 합성이다.</p>')
    for key, df in list(d["class"].items())[:3]:
        parts.append(f'<div style="margin-bottom:12px"><b style="font-size:12px">{esc(key)}</b>')
        for s in list(df.columns)[:6]:
            parts.append(f'<div style="font-size:11px;color:#64748b;margin-top:6px">{esc(s)}</div>'
                         + classbar(df[s]))
        parts.append("</div>")
    parts.append("</div></div></div>")
    return "".join(parts)


def sc_expr(d, ex):
    return (SYNTH_BANNER + '<div class="card"><h3>유전자 × 샘플 발현</h3>' + heatmap(ex) +
            '</div><p class="mut" style="font-size:12px;margin-top:12px">'
            '실제 발현 행렬은 아직 계약 산출물로 없다. '
            '<code>expression.zarr</code> 가 생기면 유전자 하나씩 부분 읽기로 바꾼다 — '
            '전체 적재는 하지 않는다.</p>')


def sc_fate(d, tr):
    return (SYNTH_BANNER + '<div class="two"><div><div class="card">'
            '<h3>pseudotime 에 따른 class 비율</h3>' + lines(tr) + '</div></div><div>'
            '<div class="card"><h3>이 화면이 필요로 하는 산출물</h3>'
            '<table><tbody>'
            '<tr><td><code>trajectory.parquet</code></td><td><span class="pill no">없음</span></td></tr>'
            '<tr><td><code>cell_metadata.parquet</code></td><td><span class="pill no">없음</span></td></tr>'
            '<tr><td><code>model_metrics.parquet</code></td><td><span class="pill">기준선만</span></td></tr>'
            '</tbody></table>'
            '<p class="mut" style="font-size:12px;margin-top:10px">'
            'Trajectory 분석은 ROADMAP Phase 07 이다. 그 전까지 이 화면은 비어 있다.</p>'
            '</div></div></div>')


def sc_pathway(d):
    pdlt = d["pathway_delta"]
    if pdlt is None:
        return '<div class="empty">pathway_delta.csv 없음</div>'
    dcols = [c for c in pdlt.columns if c.startswith("d_")]
    varied = [c for c in dcols if pdlt[c].nunique() > 1]
    parts = [tiles([(len(pdlt), "조건"), (len(dcols), "경로 좌표"), (len(varied), "실제로 변한 경로")])]
    parts.append('<div class="card"><h3>경로별 변화 폭</h3>'
                 '<p class="mut" style="font-size:12px;margin:0 0 10px">'
                 'delta 는 손으로 적지 않고 <code>media.csv</code> + <code>pathway_map.csv</code> 에서 '
                 '<b>유도한다</b>. 부호는 분자의 존재가 아니라 <b>경로 활성</b>이다.</p>')
    for c in sorted(dcols, key=lambda c: -pdlt[c].abs().max()):
        rng = float(pdlt[c].abs().max())
        parts.append(f'<div class="hbar"><span class="nm">{esc(c)}</span>'
                     f'<span class="tk"><i style="width:{min(100, rng*40):.0f}%"></i></span>'
                     f'<span class="vl">±{rng:g}</span></div>')
    parts.append("</div>")
    idc = [c for c in pdlt.columns if not c.startswith("d_")]
    parts.append('<div style="margin-top:16px">' + table(pdlt, idc + varied, limit=80) + "</div>")
    return "".join(parts)


def sc_mlexp(d):
    t = d["t00"]
    if not t:
        return '<div class="empty">T00 결과 없음</div>'
    parts = [tiles([(t["n_condition"], "조건"), (t["n_eval_condition"], "평가 조건"),
                    (t["n_study"], "연구"), (t["n_pathway_total"], "특징"),
                    (t["degeneracy"]["n_degenerate_pairs"] if isinstance(t.get("degeneracy"), dict)
                     and "n_degenerate_pairs" in t["degeneracy"] else "—", "구분 불가 쌍")])]
    parts.append('<div class="banner">MLflow 서버는 <b>아직 뜬 적이 없다</b> (AI-03). '
                 '이 화면은 지금 결과 파일을 직접 읽는다. 계약이 서면 MLflow API 로 바꾼다.</div>')
    parts.append('<div class="card"><h3>T00 — 사전 등록한 기준선</h3><table><thead><tr>'
                 '<th>기준선</th><th>MAE</th><th>r</th></tr></thead><tbody>')
    for k, v in t["baselines"].items():
        on = " style=\"font-weight:650\"" if k == t["chosen_baseline"] else ""
        parts.append(f'<tr{on}><td>{esc(k)}</td><td>{v["mae"]}</td><td>{v["r"]}</td></tr>')
    parts.append(f'</tbody></table><p style="margin:10px 0 0">채택 <b>{esc(t["chosen_baseline"])}</b> '
                 f'MAE <b>{t["T00_mae"]}</b> → 새 방법은 <b>{t["success_threshold_mae"]}</b> 이하라야 한다.</p>'
                 f'<p class="mut" style="font-size:12px">{esc(t.get("verdict",""))}</p></div>')
    return "".join(parts)


def sc_model(d):
    parts = ['<div class="banner">⚠ <b>학습된 모델이 없다.</b> 기준선만 재어 둔 상태다. '
             'scRNA 주석이 포화돼 라벨을 못 쓰므로 모델 Trial(T01)을 보류했다.</div>']
    parts.append('<div class="card"><h3>Model Registry</h3>'
                 '<table><thead><tr><th>모델</th><th>버전</th><th>alias</th><th>검증</th></tr></thead>'
                 '<tbody><tr><td colspan="4" class="mut" style="text-align:center;padding:22px">'
                 '등록된 모델 없음</td></tr></tbody></table>'
                 '<p class="mut" style="font-size:12px;margin-top:10px">'
                 '등록과 검증 통과는 다르다. <code>validated</code> alias 가 붙은 버전만 여기 노출한다.</p></div>')
    per = d["t00_per"]
    if per is not None:
        parts.append('<div class="card" style="margin-top:16px"><h3>조건별 기준선 오차 (T00)</h3>'
                     + table(per, limit=60) + "</div>")
    return "".join(parts)


def sc_reports(d):
    items = [("연구 계획", "ecosystem/docs/research/research_plan.md",
              "연구 질문 · 반증 조건 · 세부 연구 7개"),
             ("주석 판정 기준", "ai/docs/analysis/annotation_criteria.md",
              "사전 등록한 기준과 시도 기록"),
             ("T00 기준선", "ai/experiments/T00_baseline/README.md",
              "사전 등록 · 재현 실패 경위"),
             ("Data Contract", "ecosystem/contracts/DATA_CONTRACT.md",
              "산출물 명세 0.1.0-draft")]
    rows = "".join(f'<tr><td><b>{esc(a)}</b></td><td><code>{esc(b)}</code></td>'
                   f'<td class="mut">{esc(c)}</td></tr>' for a, b, c in items)
    return ('<div class="card"><h3>연구 문서</h3><table><tbody>' + rows + '</tbody></table>'
            '<p class="mut" style="font-size:12px;margin-top:10px">'
            '초안 단계라 링크 대신 경로만 둔다. 공개 시 정적 문서로 렌더링한다.</p></div>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ai", default="../stemcell-atlas-ai",
                    help="stemcell-atlas-ai 저장소 경로")
    ap.add_argument("-o", "--out", default=str(HERE / "explorer_draft.html"))
    a = ap.parse_args()
    ai = pathlib.Path(a.ai).expanduser().resolve()
    if not ai.is_dir():
        raise SystemExit(f"ai 저장소를 못 찾음: {ai}  (--ai 로 지정)")

    d = load(ai)
    pts, ex, tr = synth_umap(d), synth_expression(d), synth_trajectory()

    bodies = {
        "dataset": sc_dataset(d), "quality": sc_quality(d), "knowledge": sc_knowledge(d),
        "atlas": sc_atlas(d, pts), "expr": sc_expr(d, ex), "fate": sc_fate(d, tr),
        "pathway": sc_pathway(d), "mlexp": sc_mlexp(d), "model": sc_model(d),
        "reports": sc_reports(d),
    }
    subs = {
        "dataset": "공개 줄기세포 데이터셋 카탈로그 · 검색과 필터",
        "quality": "QC 지표 · 결측 · 주석 판정 기준 통과 여부",
        "knowledge": "세포 유형 · 마커 · 배지 성분 → 경로 매핑",
        "atlas": "세포 지도와 샘플별 조성",
        "expr": "유전자별 발현 탐색",
        "fate": "분화 궤적과 예측된 세포 상태",
        "pathway": "배지 성분에서 유도한 신호 경로 좌표",
        "mlexp": "실험 목록 · 파라미터 · 기준선",
        "model": "모델 지표 · Registry 검증 상태",
        "reports": "연구 문서",
    }
    nav = "".join(
        f'<a href="#{sid}" data-s="{sid}" onclick="show(\'{sid}\');return false">{nm}'
        + ('<span class="tag">합성</span>' if kind == "synth" else "") + "</a>"
        for sid, nm, kind in SCREENS)
    secs = "".join(
        f'<section id="{sid}"><h2>{nm}</h2><p class="sub">{subs[sid]}</p>{bodies[sid]}</section>'
        for sid, nm, _ in SCREENS)

    html = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only">
<title>StemCell Atlas Explorer — 화면 초안</title>
<style>{CSS}</style></head><body>
<div class="wrap">
<nav><h1>StemCell Atlas</h1><p class="sl">Explorer — 화면 초안</p>{nav}
<p class="sl" style="margin-top:18px;line-height:1.5">생성 {pd.Timestamp.now():%Y-%m-%d}<br>
Data Contract 0.1.0-draft</p></nav>
<main>
<div class="banner" style="background:#eff6ff;border-color:#bfdbfe;color:#1e3a8a">
<b>이것은 화면 초안(mockup)입니다.</b> Data Contract 가 확정되기 전에 어떤 산출물이 필요한지
드러내려고 만들었습니다. 실제 Explorer 는 Next.js + FastAPI 로 만듭니다.
<b>합성</b> 표시가 붙은 화면은 가짜 데이터입니다.</div>
{secs}
</main></div>
<script>{JS}</script></body></html>"""
    out = pathlib.Path(a.out)
    out.write_text(html, encoding="utf-8")
    real = sum(1 for _, _, k in SCREENS if k == "real")
    print(f"{out}  ({len(html)/1024:.0f} KB)")
    print(f"화면 {len(SCREENS)}개 — 실제 데이터 {real}개 · 합성 {len(SCREENS)-real}개")


if __name__ == "__main__":
    main()
