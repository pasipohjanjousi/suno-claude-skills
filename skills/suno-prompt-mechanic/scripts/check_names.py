"""Flag artist/band names (and collision words) in a Suno prompt before it is used.

Usage: python check_names.py "<prompt text>"     (or pipe the prompt on stdin)
Exit 0 = clean, 1 = hits found. Single-word hits are possible collisions (e.g. "Genesis", "Heart"):
Suno may read them as names; rephrase unless the word is essential.
"""
import csv, json, re, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
# ponytail: hand list of known collisions; extend when Suno silently rewrites a word
COLLISIONS = {"capo", "genesis", "rush", "cream", "queen", "kiss", "journey", "boston",
              "chicago", "europe", "muse"}


def load_names():
    names = set(COLLISIONS)
    with open(DATA / "promptone.csv", encoding="utf-8") as f:
        names |= {r["artist"] for r in csv.DictReader(f) if r["artist"]}
    raw = (DATA / "artist_styles.json").read_bytes().decode("utf-8", errors="replace")
    names |= set(json.loads(raw)["artists"])
    for line in (DATA / "artist-blocklist.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*([^|]+?)\s*\|", line)
        if m and m.group(1) not in ("Don't Say",) and not m.group(1).startswith("-"):
            names.add(m.group(1))
    return {n.strip().lower() for n in names if len(n.strip()) > 2}


def check(prompt, names):
    hits = []
    for n in names:
        if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", prompt, re.IGNORECASE):
            hits.append(n)
    return sorted(hits, key=str.lower)


if __name__ == "__main__":
    names = load_names()
    # self-check: a name and a collision are caught, a clean prompt passes
    assert "peter gabriel" in check("art rock like Peter Gabriel", names | {"peter gabriel"})
    assert "genesis" in check("Genesis-style prog", names)
    assert not check("slow art rock, surdo pulse, synth bagpipe drone", names - COLLISIONS)
    text = " ".join(sys.argv[1:]) or sys.stdin.read()
    hits = check(text, names)
    for h in hits:
        print(("possible collision: " if " " not in h else "NAME: ") + h)
    print(f"{len(hits)} hit(s) in {len(text)} chars")
    sys.exit(1 if hits else 0)
