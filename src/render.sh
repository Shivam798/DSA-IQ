#!/usr/bin/env bash
# Render every playbook source to a PDF one directory up.
#   ./render.sh              -> render everything
#   ./render.sh graphs       -> render only src/graphs.html
set -euo pipefail

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$(cd "$SRC/.." && pwd)"

# source basename -> output PDF name
pdf_name() {
  case "$1" in
    sheet)                 echo "DSA-Sheet" ;;
    backtracking)          echo "DSA-Backtracking" ;;
    dynamic-programming)   echo "DSA-Dynamic-Programming" ;;
    graphs)                echo "DSA-Graphs" ;;
    trees)                 echo "DSA-Trees-and-Tries" ;;
    arrays-hashing)        echo "DSA-Arrays-and-Hashing" ;;
    two-pointers)          echo "DSA-Two-Pointers" ;;
    sliding-window)        echo "DSA-Sliding-Window" ;;
    binary-search)         echo "DSA-Binary-Search" ;;
    stack)                 echo "DSA-Stack" ;;
    heap)                  echo "DSA-Heap" ;;
    intervals)             echo "DSA-Intervals" ;;
    linked-list)           echo "DSA-Linked-List" ;;
    greedy)                echo "DSA-Greedy" ;;
    bit-manipulation)      echo "DSA-Bit-Manipulation" ;;
    math-geometry)         echo "DSA-Math-and-Geometry" ;;
    stock-trading)         echo "DSA-Buy-and-Sell-Stock" ;;
    pocket-tier1)          echo "DSA-Pocket-Tier-1" ;;
    *)                     echo "DSA-$1" ;;
  esac
}

# generated sources are compiled before printing
if [ $# -eq 0 ] || [ "${1:-}" = "sheet" ]; then
  python3 "$SRC/build-sheet.py"
fi
if [ $# -eq 0 ] || [ "${1:-}" = "pocket-tier1" ]; then
  python3 "$SRC/build-pocket.py"
fi

targets=()
if [ $# -gt 0 ]; then
  for a in "$@"; do targets+=("$SRC/$a.html"); done
else
  for f in "$SRC"/*.html; do targets+=("$f"); done
fi

for f in "${targets[@]}"; do
  base="$(basename "$f" .html)"
  out="$OUT/$(pdf_name "$base").pdf"
  "$CHROME" --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer \
            --virtual-time-budget=6000 --print-to-pdf="$out" "file://$f" 2>/dev/null
  pages=$(python3 -c "
import sys
d=open(sys.argv[1],'rb').read()
print(d.count(b'/Type /Page') - d.count(b'/Type /Pages'))" "$out")
  printf '%-34s -> %-38s %3s pages\n' "$base.html" "$(basename "$out")" "$pages"
done
