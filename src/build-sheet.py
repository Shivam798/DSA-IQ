#!/usr/bin/env python3
"""Render DSA-Sheet.csv into sheet.html (then Chrome prints it to PDF).

Usage:  python3 build-sheet.py          # writes src/sheet.html
Re-run this after editing DSA-Sheet.csv (e.g. flipping a Done to Yes).
"""
import csv, html, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, os.pardir, 'DSA-Sheet.csv')
OUT = os.path.join(HERE, 'sheet.html')

# volume -> its title; volumes are numbered in DSA-Sheet.csv pattern order
VOL_TITLE = {
    'Vol I': 'Arrays & Hashing', 'Vol II': 'Two Pointers', 'Vol III': 'Sliding Window',
    'Vol IV': 'Stack', 'Vol V': 'Binary Search', 'Vol VI': 'Linked List',
    'Vol VII': 'Trees & Tries', 'Vol VIII': 'Heap', 'Vol IX': 'Backtracking',
    'Vol X': 'Graphs', 'Vol XI': 'Dynamic Programming', 'Vol XII': 'Greedy',
    'Vol XIII': 'Intervals', 'Vol XIV': 'Math & Geometry', 'Vol XV': 'Bit Manipulation',
}

def e(s):
    return html.escape(s or '')

with open(CSV, newline='', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

total = len(rows)
done = sum(1 for r in rows if r['Done'].strip().lower() == 'yes')

# ---- per-pattern rollup -----------------------------------------------------
by_pat = collections.OrderedDict()
for r in sorted(rows, key=lambda r: (r['Pattern'], int(r['Rank']))):
    by_pat.setdefault(r['Pattern'], []).append(r)

# ---- per-tier rollup --------------------------------------------------------
by_tier = collections.defaultdict(list)
for r in rows:
    by_tier[r['Tier']].append(r)

DIFF_ORDER = {'Easy': 0, 'Medium': 1, 'Hard': 2}
parts = []
A = parts.append

A('''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>The Sheet — 142 Questions</title>
<link rel="stylesheet" href="playbook.css">
<style>
  td.rk{font-family:"SF Mono",Menlo,monospace;font-size:7.4pt;color:var(--mut);}
  td.dn{text-align:center;font-weight:700;}
  .yes{color:var(--green);} .no{color:#c9ced6;}
  td.co{font-size:7.4pt;color:var(--mut);}
  .bar{height:7px;background:var(--line2);border-radius:4px;overflow:hidden;min-width:34mm;}
  .bar > i{display:block;height:100%;background:var(--green);}
  .pill{font-family:Helvetica,Arial,sans-serif;font-size:7pt;font-weight:700;padding:1px 5px;
        border-radius:3px;background:var(--accent-bg);color:var(--accent);white-space:nowrap;}
  h3.pat{display:flex;align-items:baseline;gap:10px;}
  h3.pat .cnt{font-size:8pt;font-weight:400;color:var(--mut);margin-left:auto;}
</style></head><body>''')

# ------------------------------ cover ---------------------------------------
A(f'''<section class="cover">
  <div class="kicker">DSA Pattern Playbook &middot; The Index</div>
  <h1>The Sheet</h1>
  <div class="rule"></div>
  <div class="sub">{total} interview questions across 18 patterns, ranked and tiered &mdash; and which volume of the playbook explains each one.</div>
  <div class="toc">
    <div class="row"><div class="n">01</div><div class="t">Progress</div><div class="d">Coverage per pattern, per tier, and which playbook volume to read for it.</div></div>
    <div class="row"><div class="n">02</div><div class="t">By Pattern</div><div class="d">The full sheet grouped the way you study it &mdash; every question with difficulty, tier, companies and key technique.</div></div>
    <div class="row"><div class="n">03</div><div class="t">By Tier</div><div class="d">The same {total} questions in revision order: tier 1 must-know first.</div></div>
  </div>
  <div class="meta">Source of truth is <span class="mono">DSA-Sheet.csv</span> &mdash; edit that, then re-run <span class="mono">src/build-sheet.py</span> and re-print.</div>
</section>''')

# ------------------------------ 1. progress ----------------------------------
A('<section class="page-break"><h2><span class="num">01</span>Progress</h2>')
pct = round(100 * done / total)
A(f'<p class="lead"><b>{done} of {total}</b> marked done ({pct}%). Tier 1 is the must-know core; tier 3 is polish.</p>')

A('<table><tr><th style="width:20%">Pattern</th><th style="width:8%">Total</th><th style="width:8%">Done</th>'
  '<th style="width:24%">Coverage</th><th style="width:14%">Tier 1 / 2 / 3</th><th style="width:26%">Playbook volume</th></tr>')
for pat, rs in sorted(by_pat.items(), key=lambda kv: -len(kv[1])):
    d = sum(1 for r in rs if r['Done'].strip().lower() == 'yes')
    t1 = sum(1 for r in rs if r['Tier'] == '1')
    t2 = sum(1 for r in rs if r['Tier'] == '2')
    t3 = sum(1 for r in rs if r['Tier'] == '3')
    vol = rs[0]['Playbook']
    w = round(100 * d / len(rs))
    A(f'<tr><td><b>{e(pat)}</b></td><td>{len(rs)}</td><td>{d}</td>'
      f'<td><span class="bar"><i style="width:{w}%"></i></span></td>'
      f'<td>{t1} / {t2} / {t3}</td><td><span class="pill">{e(vol)}</span> {e(VOL_TITLE.get(vol, ""))}</td></tr>')
A(f'<tr><td><b>TOTAL</b></td><td><b>{total}</b></td><td><b>{done}</b></td>'
  f'<td><span class="bar"><i style="width:{pct}%"></i></span></td><td>'
  f'{len(by_tier["1"])} / {len(by_tier["2"])} / {len(by_tier["3"])}</td><td></td></tr>')
A('</table>')

A('''<div class="box key"><div class="lbl">How to use this with the playbook</div>
<p style="margin-bottom:0">Each volume teaches <b>one template plus the knobs that vary it</b>, then works the questions from this
sheet as cards. Read a volume's &sect;1&ndash;&sect;2 once, then solve that pattern's tier 1 rows here from scratch before
looking at &sect;3. Flip the <span class="mono">Done</span> column in the CSV as you go and re-run the build script &mdash;
the bars above are generated from it.</p></div>''')
A('</section>')

# ------------------------------ 2. by pattern --------------------------------
A('<section class="page-break"><h2><span class="num">02</span>By Pattern</h2>'
  '<p class="lead">Grouped the way you study. Within a pattern, rows are in the sheet\'s own rank order.</p>')
for pat, rs in by_pat.items():
    d = sum(1 for r in rs if r['Done'].strip().lower() == 'yes')
    vol = rs[0]['Playbook']
    A(f'<h3 class="pat">{e(pat)} <span class="pill">{e(vol)} &middot; {e(VOL_TITLE.get(vol, ""))}</span>'
      f'<span class="cnt">{d}/{len(rs)} done</span></h3>')
    A('<table><tr><th style="width:5%">#</th><th style="width:33%">Question</th><th style="width:9%">Diff</th>'
      '<th style="width:6%">Tier</th><th style="width:6%">Done</th><th style="width:41%">Key technique</th></tr>')
    for r in rs:
        yes = r['Done'].strip().lower() == 'yes'
        A(f'<tr><td class="rk">{e(r["Rank"])}</td><td>{e(r["Question"])}</td><td>{e(r["Difficulty"])}</td>'
          f'<td>{e(r["Tier"])}</td><td class="dn {"yes" if yes else "no"}">{"&#10003;" if yes else "&mdash;"}</td>'
          f'<td>{e(r["Key Technique"])}<br><span class="co">{e(r["Companies"])}</span></td></tr>')
    A('</table>')
A('</section>')

# ------------------------------ 3. by tier -----------------------------------
A('<section class="page-break"><h2><span class="num">03</span>By Tier</h2>'
  '<p class="lead">Revision order. Finish tier 1 across every pattern before starting tier 2 &mdash; breadth beats depth '
  'for interview coverage.</p>')
LABEL = {'1': 'Tier 1 &mdash; must know cold', '2': 'Tier 2 &mdash; expected at senior level',
         '3': 'Tier 3 &mdash; polish and rounding out'}
for tier in ('1', '2', '3'):
    rs = sorted(by_tier[tier], key=lambda r: (DIFF_ORDER.get(r['Difficulty'], 9), r['Pattern']))
    d = sum(1 for r in rs if r['Done'].strip().lower() == 'yes')
    A(f'<h3 class="pat">{LABEL[tier]} <span class="cnt">{d}/{len(rs)} done</span></h3>')
    A('<table><tr><th style="width:5%">#</th><th style="width:36%">Question</th><th style="width:20%">Pattern</th>'
      '<th style="width:9%">Diff</th><th style="width:6%">Done</th><th style="width:24%">Companies</th></tr>')
    for r in rs:
        yes = r['Done'].strip().lower() == 'yes'
        A(f'<tr><td class="rk">{e(r["Rank"])}</td><td>{e(r["Question"])}</td><td>{e(r["Pattern"])}</td>'
          f'<td>{e(r["Difficulty"])}</td><td class="dn {"yes" if yes else "no"}">'
          f'{"&#10003;" if yes else "&mdash;"}</td><td class="co">{e(r["Companies"])}</td></tr>')
    A('</table>')
A(f'<p class="foot">DSA Pattern Playbook &middot; The Index &middot; generated from DSA-Sheet.csv &middot; '
  f'{total} questions, {done} done</p>')
A('</section></body></html>')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(parts))
print(f'wrote {OUT}  ({total} questions, {done} done, {len(by_pat)} patterns)')
