#!/usr/bin/env python3
"""Compile pocket-tier1.txt into pocket-tier1.html using the playbook idiom.

Source format
-------------
    === <rank> | <title> | LC <n> | <difficulty> | <pattern> | <url>
    tag: <key pattern, one line>
    ask: <companies>
    --- <rung> | <name> | <complexity>            (append * to the rung for optimal)
    prose paragraph
    ```java
    code
    ```
    > takeaway line

A rung with no code block renders as a mention-only rung (prose only), which is how
you handle an approach you name in the room but do not write out.
"""
import html
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
SHEET = SRC / "pocket-tier1.txt"
OUT = SRC / "pocket-tier1.html"

KEYWORDS = {
    "abstract", "boolean", "break", "byte", "case", "catch", "char", "class", "continue",
    "default", "do", "double", "else", "extends", "final", "finally", "float", "for",
    "if", "implements", "import", "instanceof", "int", "interface", "long", "new",
    "private", "protected", "public", "return", "short", "static", "super", "switch",
    "this", "throw", "throws", "try", "void", "while",
}
LITERALS = {"true", "false", "null"}

TOKEN = re.compile(
    r"""(?P<comment>//[^\n]*)
      | (?P<string>"(?:[^"\\\n]|\\.)*")
      | (?P<charlit>'(?:[^'\\\n]|\\.)*')
      | (?P<number>\b\d+(?:\.\d+)?[LlDdFf]?\b)
      | (?P<word>[A-Za-z_][A-Za-z_0-9]*)""",
    re.VERBOSE,
)


def highlight(code: str) -> str:
    """Escape, then wrap Java tokens in the stylesheet's .c/.k/.s spans."""
    def sub(m: re.Match) -> str:
        kind = m.lastgroup
        text = html.escape(m.group(), quote=False)
        if kind == "comment":
            return f'<span class="c">{text}</span>'
        if kind in ("string", "charlit"):
            return f'<span class="s">{text}</span>'
        if kind == "number":
            return f'<span class="s">{text}</span>'
        word = m.group()
        if word in KEYWORDS:
            return f'<span class="k">{text}</span>'
        if word in LITERALS:
            return f'<span class="k">{text}</span>'
        return text

    # escape everything the tokenizer will not touch, token by token
    out, last = [], 0
    for m in TOKEN.finditer(code):
        out.append(html.escape(code[last:m.start()], quote=False))
        out.append(sub(m))
        last = m.end()
    out.append(html.escape(code[last:], quote=False))
    return "".join(out)


def inline(text: str) -> str:
    """`code` -> <code>, **bold** -> <b>, *em* -> <em>, with escaping.

    Code spans are pulled out to placeholders first so that emphasis is free to
    span them -- `**\u0060Math.max\u0060 is mandatory.**` has to bold the whole phrase.
    """
    spans: list[str] = []

    def stash(m: re.Match) -> str:
        spans.append(f"<code>{html.escape(m.group(1), quote=False)}</code>")
        return f"\x00{len(spans) - 1}\x00"

    stashed = re.sub(r"`([^`]+)`", stash, text)
    out = html.escape(stashed, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", out)
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], out)


def parse(raw: str):
    problems, cur, rung = [], None, None
    lines = raw.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("==="):
            bits = [b.strip() for b in line[3:].split("|")]
            rank, title, lc, diff, pattern, url = bits
            cur = dict(rank=rank, title=title, lc=lc, diff=diff, pattern=pattern,
                       url=url, tag="", ask="", rungs=[])
            problems.append(cur)
            rung = None
        elif line.startswith("tag:"):
            cur["tag"] = line[4:].strip()
        elif line.startswith("ask:"):
            cur["ask"] = line[4:].strip()
        elif line.startswith("---"):
            num, name, cx = [b.strip() for b in line[3:].split("|")]
            final = num.endswith("*")
            rung = dict(num=num.rstrip("*"), name=name, cx=cx, final=final, blocks=[])
            cur["rungs"].append(rung)
        elif line.startswith("```"):
            lang = line[3:].strip()
            body, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            rung["blocks"].append(("code", "\n".join(body), lang))
        elif line.startswith(">"):
            rung["blocks"].append(("note", line[1:].strip(), ""))
        elif line.strip():
            rung["blocks"].append(("p", line.strip(), ""))
        i += 1
    return problems


def render_problem(p: dict) -> str:
    lc = f'<span class="lc">{html.escape(p["lc"])}</span>'
    head = (
        f'  <div class="head">\n'
        f'    <div class="t"><span class="bdg s">#{p["rank"]}</span>'
        f'<a href="{html.escape(p["url"], quote=True)}">{inline(p["title"])}</a> &middot; {lc}</div>\n'
        f'    <div class="tag">{html.escape(p["diff"])} &middot; {inline(p["pattern"])}</div>\n'
        f'  </div>\n'
    )
    body = ['  <div class="body">']
    if p["tag"] or p["ask"]:
        strip = []
        if p["tag"]:
            strip.append(f'<b>Key idea</b> {inline(p["tag"])}')
        if p["ask"]:
            strip.append(f'<b>Asked at</b> {inline(p["ask"])}')
        body.append(f'    <div class="knobs">{" &nbsp;&middot;&nbsp; ".join(strip)}</div>')
    for r in p["rungs"]:
        cls = "step final" if r["final"] else "step"
        label = f'{r["num"]}' + (" &nbsp;&#10003;" if r["final"] else "")
        body.append(f'    <div class="{cls}">')
        body.append(
            f'      <div class="sh"><span class="sn">{label}</span> {inline(r["name"])}'
            f' <span class="cx">{inline(r["cx"])}</span></div>'
        )
        for kind, text, lang in r["blocks"]:
            if kind == "code":
                body.append(f'<pre>{highlight(text)}</pre>')
            elif kind == "note":
                body.append(f'      <p class="tk">{inline(text)}</p>')
            else:
                body.append(f'      <p class="pr">{inline(text)}</p>')
        body.append('    </div>')
    body.append('  </div>')
    return f'<div class="prob flow">\n{head}{chr(10).join(body)}\n</div>\n'


def render_index(problems) -> str:
    rows = []
    for p in problems:
        rows.append(
            f'  <tr><td class="r">{p["rank"]}</td>'
            f'<td><a href="{html.escape(p["url"], quote=True)}">{inline(p["title"])}</a> '
            f'<span class="lcx">{html.escape(p["lc"])}</span></td>'
            f'<td>{html.escape(p["diff"])}</td>'
            f'<td>{inline(p["pattern"])}</td>'
            f'<td>{inline(p["tag"])}</td></tr>'
        )
    return (
        '<table class="idx">\n'
        '  <tr><th>#</th><th>Question</th><th>Diff</th><th>Pattern</th><th>Key idea</th></tr>\n'
        + "\n".join(rows) + "\n</table>\n"
    )


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pocket Reference &mdash; Tier 1</title>
<link rel="stylesheet" href="playbook.css">
<style>
/* pocket-specific: many short cards, so let a card break and keep rungs intact */
.prob.flow{ page-break-inside:auto; }
.prob.flow > .head{ page-break-after:avoid; }
.prob.flow > .head .t a{ color:inherit; text-decoration:none; }
.prob.flow > .head .t a:hover{ text-decoration:underline; }
.step{ page-break-inside:avoid; margin:7px 0; }
.step > .sh{ font-size:9pt; }
p.pr{ font-size:8.7pt; margin:0 0 4px; }
p.tk{ font-size:8.4pt; color:var(--ink2); margin:4px 0 0; padding-left:8px;
      border-left:2px solid var(--line); }
p.tk b{ color:var(--red); }
.knobs{ font-size:7.2pt; }
table.idx{ font-size:7.6pt; }
table.idx td.r{ font-family:"SF Mono",Menlo,monospace; color:var(--accent); font-weight:700; }
table.idx td a{ color:var(--ink); text-decoration:none; font-weight:600; }
table.idx .lcx{ color:var(--mut); font-family:"SF Mono",Menlo,monospace; font-size:7pt; }
table.idx{ page-break-inside:auto; }
table.idx tr{ page-break-inside:avoid; }
.legend{ display:flex; gap:14px; font-size:8.2pt; margin:8px 0 10px; }
</style>
</head>
<body>
"""


def main() -> None:
    problems = parse(SHEET.read_text(encoding="utf-8"))
    hard = sum(1 for p in problems if p["diff"] == "Hard")
    med = sum(1 for p in problems if p["diff"] == "Medium")
    easy = sum(1 for p in problems if p["diff"] == "Easy")
    rungs = sum(len(p["rungs"]) for p in problems)

    doc = [HEAD]
    doc.append(f"""<!-- ============================ COVER ============================ -->
<section class="cover">
  <div class="kicker">DSA Pattern Playbook &middot; Pocket Reference</div>
  <h1>Tier&nbsp;1</h1>
  <div class="rule"></div>
  <div class="sub">The {len(problems)} questions that actually get asked, each one solved the way you
  should say it out loud: brute force first, then every refinement, then the one you write on
  the board. Read it the night before.</div>

  <div class="toc">
    <div class="row"><div class="n">01</div><div class="t">The Index</div><div class="d">All {len(problems)} questions with pattern and one-line key idea. Scan this first; if a row's key idea doesn't come back to you, go read that card.</div></div>
    <div class="row"><div class="n">02</div><div class="t">How to Answer</div><div class="d">The four sentences that carry a DSA round, and what the ladder in each card is for.</div></div>
    <div class="row"><div class="n">03</div><div class="t">The Questions</div><div class="d">One card per question, in frequency order. Every rung has complete, runnable Java &mdash; the green rung is the one to write.</div></div>
  </div>

  <div class="meta">Java &nbsp;&middot;&nbsp; {easy} Easy &middot; {med} Medium &middot; {hard} Hard &nbsp;&middot;&nbsp;
  {rungs} coded approaches across {len(problems)} questions &nbsp;&middot;&nbsp; ranked by asked-frequency, not by difficulty</div>
</section>
""")

    doc.append("""<!-- ============================ 1. INDEX ============================ -->
<section class="page-break">
<h2><span class="num">01</span>The Index</h2>
<p class="lead">Frequency order &mdash; #1 is the one you are most likely to be handed. Titles link to LeetCode.</p>
""")
    doc.append(render_index(problems))
    doc.append("</section>\n")

    doc.append("""<!-- ============================ 2. HOW TO ANSWER ============================ -->
<section class="page-break">
<h2><span class="num">02</span>How to Answer</h2>

<p class="lead">A DSA round is not a search for the optimal solution. It is a demonstration that you can
find one. The ladder in every card is the script for that.</p>

<h3>The four sentences</h3>
<ol>
  <li><b>Restate and pin the constraints.</b> &ldquo;n up to 10&#8309;, values can be negative, and I can assume exactly one answer &mdash; correct?&rdquo; This is where you catch the trick, and it costs twenty seconds.</li>
  <li><b>Name the brute force and its cost.</b> &ldquo;The obvious thing is every pair, O(n&sup2;).&rdquo; You now have a correct baseline on the table, which means you can never score zero.</li>
  <li><b>Say what is wasteful about it.</b> This is the whole interview. &ldquo;I'm recomputing 'have I seen the complement' from scratch each time&rdquo; &mdash; the data structure follows from the sentence.</li>
  <li><b>State the target complexity, then write it.</b> &ldquo;That gets me O(n) time, O(n) space. Writing that.&rdquo; Only now touch the keyboard.</li>
</ol>

<div class="box key">
  <div class="lbl">Reading the rungs</div>
  <p>Each card is a ladder. Rung&nbsp;1 is the brute force you should <em>say</em>; middle rungs are the
  refinements that show the reasoning; the <b>green rung</b> is the one you should <em>write</em>. Some
  cards have two rungs and some have four &mdash; a few problems (most grid BFS/DFS, most design
  questions) have no meaningful brute force, and pretending otherwise wastes the room's time.</p>
</div>

<div class="box win">
  <div class="lbl">If you are short on time</div>
  <p>Read the head bar and the green rung of every card, and skip the rest. That is the 60 optimal
  solutions in about a third of the pages. Come back for the brute forces only on the questions where
  you would struggle to explain <em>why</em> the optimal one is faster.</p>
</div>

<div class="box warn">
  <div class="lbl">The three things that actually fail candidates</div>
  <ul>
    <li><b>Silence.</b> A wrong idea narrated out loud scores better than a right idea typed in silence.</li>
    <li><b>Skipping to the optimal.</b> It reads as memorised, and the follow-up (&ldquo;why does that work?&rdquo;) then lands on nothing.</li>
    <li><b>Not testing.</b> Walk one small input through your code line by line before you say you're done. Empty input, single element, all-duplicates.</li>
  </ul>
</div>

<div class="box trap">
  <div class="lbl">Java specifics that bite under pressure</div>
  <ul>
    <li><code>int</code> overflow in <code>(lo + hi) / 2</code> &mdash; write <code>lo + (hi - lo) / 2</code>.</li>
    <li><code>==</code> on boxed <code>Integer</code> beyond &plusmn;127 compares references. Use <code>.equals</code>, or unbox to <code>int</code>.</li>
    <li><code>PriorityQueue</code> is a <em>min</em>-heap. For a max-heap: <code>new PriorityQueue&lt;&gt;(Comparator.reverseOrder())</code>.</li>
    <li><code>map.get(k)</code> returns <code>null</code>, not <code>0</code>. Use <code>getOrDefault</code> / <code>merge</code>.</li>
    <li><code>Arrays.sort</code> on <code>int[]</code> is a dual-pivot quicksort (O(n&sup2;) adversarially); on <code>Integer[]</code> it is a stable merge sort.</li>
  </ul>
</div>
</section>
""")

    doc.append("""<!-- ============================ 3. THE QUESTIONS ============================ -->
<section class="page-break">
<h2><span class="num">03</span>The Questions</h2>
<p class="lead">Frequency order. Head bar links to LeetCode; the green rung is the one to write.</p>
""")
    for p in problems:
        doc.append(render_problem(p))
    doc.append('<div class="foot">Pocket Reference &middot; Tier 1 &mdash; DSA Pattern Playbook. '
               'Rebuild with <code>./render.sh pocket-tier1</code>.</div>\n')
    doc.append("</section>\n</body>\n</html>\n")

    OUT.write_text("".join(doc), encoding="utf-8")
    print(f"{SHEET.name} -> {OUT.name}: {len(problems)} questions, {rungs} coded rungs")


if __name__ == "__main__":
    main()
