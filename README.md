# DSA Pattern Playbook

Interview-prep reference PDFs, one per pattern. Every volume has the same four-section shape:

| § | Section | What it holds |
|---|---------|---------------|
| 01 | **The Template** | The one skeleton the whole pattern reduces to. For patterns with a graded set of solutions (DP, Two Pointers, Binary Search), this is an **approach ladder** — brute force → the refinement → the optimal — written in the order you'd present them in an interview. |
| 02 | **The Knobs** | The handful of switches that turn one problem in the family into another, and the exact line of code each one controls. |
| 03 | **The Questions** | Every question from `DSA-Sheet.csv` for that pattern, plus commonly-asked ones the sheet misses. Each card: knob settings → code → the one gotcha. |
| 04 | **Reference** | Complexity table, top bugs in the order they bite, a narration script for the room, a practice ladder. |

## Contents

| PDF | Covers |
|-----|--------|
| `DSA-Sheet.pdf` | The index — all 142 questions by pattern and by tier, with progress bars |
| `DSA-Backtracking.pdf` | Vol I — subsets, permutations, combination sum, partitioning, grids, N-Queens |
| `DSA-Dynamic-Programming.pdf` | Vol II — the recursion → memo → tabulate → optimise ladder, 8 DP families |

## The sheet

`DSA-Sheet.csv` is the source of truth for what to solve and what is done.
Flip a `Done` cell to `Yes`, then rebuild — the progress bars are generated from it.

```bash
cd src
./render.sh                 # rebuild every PDF
./render.sh sheet           # just the index (re-reads the CSV)
./render.sh dynamic-programming
```

## Editing a volume

Each `src/<pattern>.html` is a standalone document that links `src/playbook.css`.
Change the CSS once and every volume restyles. Rendering is headless Chrome — no
dependencies beyond Chrome and Python 3.
