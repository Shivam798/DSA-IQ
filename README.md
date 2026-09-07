# DSA Pattern Playbook

Interview-prep reference PDFs, one per pattern. Sixteen volumes plus an index over the
142-question sheet, and a pocket reference over the Tier-1 questions for night-before review.

Every volume has the same four-section shape:

| § | Section | What it holds |
|---|---------|---------------|
| 01 | **The Template** | The one skeleton the whole pattern reduces to. Where a problem family has a graded set of solutions, this is an **approach ladder** — brute force → each refinement → optimal — written in the order you'd present them in an interview, because that's how you should answer. |
| 02 | **The Knobs** | The handful of switches that turn one problem in the family into another, and the exact line of code each one controls. |
| 03 | **The Questions** | Every question from `DSA-Sheet.csv` for that pattern, plus commonly-asked ones the sheet misses. Each card: knob settings → code → the one gotcha. |
| 04 | **Reference** | Complexity table, top bugs in the order they bite, a narration script for the room, a practice ladder. |

## Contents

| PDF | Pages | Covers |
|-----|-------|--------|
| `DSA-Sheet.pdf` | 17 | The index — all 142 questions by pattern and by tier, with progress bars |
| `DSA-Arrays-and-Hashing.pdf` | 10 | Vol I — the four hash shapes, prefix sums, bucket sort |
| `DSA-Two-Pointers.pdf` | 9 | Vol II — converging / fast-slow / read-write, and the discard proof |
| `DSA-Sliding-Window.pdf` | 10 | Vol III — expand-shrink-record, longest vs shortest, monotonic deque |
| `DSA-Stack.pdf` | 9 | Vol IV — nesting, and the monotonic stack's four variants |
| `DSA-Binary-Search.pdf` | 16 | Vol V — the boundary template, minimise/maximise on the answer, rotated arrays, peaks and bitonic |
| `DSA-Linked-List.pdf` | 10 | Vol VI — four primitives, Floyd's two phases, LRU |
| `DSA-Trees-and-Tries.pdf` | 12 | Vol VII — the recursive shape, traversal orders, BST, LCA, construction, tries |
| `DSA-Heap.pdf` | 9 | Vol VIII — bounded top-k, quickselect, two heaps, k-way merge |
| `DSA-Backtracking.pdf` | 16 | Vol IX — subsets, permutations, combination sum, partitioning, grids, N-Queens |
| `DSA-Graphs.pdf` | 13 | Vol X — DFS/BFS, topo sort, union-find, Dijkstra → Bellman-Ford, MST, Eulerian |
| `DSA-Dynamic-Programming.pdf` | 27 | Vol XI — the recursion → memo → tabulate → optimise ladder; 8 DP families |
| `DSA-Greedy.pdf` | 9 | Vol XII — exchange arguments, and the greedy/DP boundary |
| `DSA-Intervals.pdf` | 8 | Vol XIII — sort by start vs by end, sweep line, greedy scheduling |
| `DSA-Math-and-Geometry.pdf` | 9 | Vol XIV — coordinate transforms, boundary walks, overflow discipline |
| `DSA-Bit-Manipulation.pdf` | 8 | Vol XV — six primitives, XOR properties, bitmasks as sets |
| `DSA-Buy-and-Sell-Stock.pdf` | 13 | Vol XVI — LC 121/122/123/188/309/714 as one state machine with three knobs |
| `DSA-Pocket-Tier-1.pdf` | 72 | Pocket Reference — the 60 Tier-1 questions, each as a brute-force → optimal ladder in full Java |

Volumes cross-reference each other, so a problem is explained once and pointed at
elsewhere — Word Search II lives in Vol IX even though the sheet files it under Tries;
Target Sum lives in Vol XI even though it starts as backtracking.

## Sheet questions vs extras

Every problem card carries a badge:

- **`#40 · T1`** — the question is on your sheet, showing its rank and tier. **These are the ones to cover.**
- **`EXTRA`** — not on the sheet, but commonly asked. Optional.

127 of the 164 cards contain a sheet question; 37 are extras-only. All 142 sheet
questions appear in some volume. A further ~45 extras appear only as a table row or a
sibling pointer rather than a full card.

Badges are generated from `DSA-Sheet.csv`, so if you add a row to the sheet, that
problem's card will pick up its rank and tier on the next render.

## The pocket reference

`DSA-Pocket-Tier-1.pdf` is shaped differently from the volumes. Instead of teaching a
pattern, it walks the 60 Tier-1 questions **in asked-frequency order** — #1 is the one you
are most likely to be handed — and gives each one an approach ladder in the order you
should say it out loud:

- **Rung 1** is the brute force you *say*, with the sentence explaining what is wasteful about it.
- **Middle rungs** are the refinements that show the reasoning rather than a memorised answer.
- **The green rung** is the one you *write*, with the traps that actually fail candidates.

Every rung is complete, runnable Java — 149 coded approaches across the 60 questions.
Problems with no honest brute force (grid BFS/DFS, most design questions) get two rungs
instead of three; a few get four.

Source is `src/pocket-tier1.txt`, a plain-text format compiled to HTML by
`src/build-pocket.py` (Java syntax highlighting is generated, not hand-written):

```
=== <rank> | <title> | LC <n> | <difficulty> | <pattern> | <url>
tag: <one-line key idea>
ask: <companies>
--- <rung> | <name> | <complexity>          # append * to the rung to mark it optimal
prose, ```java fenced code, and > takeaway lines
```

Every code block in that file compiles and passes a case suite (including the edge cases
each takeaway calls out); LC 98's rung 1 is deliberately wrong and is asserted to fail,
because naming and rejecting it is the point of that card.

## The sheet

`DSA-Sheet.csv` is the source of truth for what to solve and what's done.
Flip a `Done` cell to `Yes`, then rebuild — the progress bars are generated from it.

```bash
cd src
./render.sh                      # rebuild every PDF
./render.sh sheet                # just the index (re-reads the CSV)
./render.sh pocket-tier1          # just the pocket reference (recompiles the .txt)
./render.sh dynamic-programming  # one volume
```

## Editing a volume

Each `src/<pattern>.html` is a standalone document linking `src/playbook.css`.
Change the CSS once and every volume restyles. Rendering is headless Chrome — no
dependencies beyond Chrome and Python 3.

Layout conventions used by the CSS: `.step` for approach-ladder rungs, `.prob` for
problem cards, `.knobs` for the settings strip, `.box.key/.win/.warn/.trap` for
callouts, `.tree` for ASCII diagrams.
