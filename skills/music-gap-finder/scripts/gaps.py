"""Music map holes: places on a map of ~102,000 albums where no album sits yet.

  python gaps.py list [WORD]   holes, optionally only those whose neighbours match WORD (genre, artist, title)
  python gaps.py show N        hole N: its 12 neighbours plus more albums around it
  python gaps.py near TEXT     where albums matching TEXT sit, and the nearest holes
  python gaps.py --selftest

Standard library only. Data: ../data/holes.json and ../data/albums.jsonl.gz (see ../data/SOURCES.md).
"""
import collections, gzip, json, math, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def load_holes():
    return json.loads((DATA / "holes.json").read_text(encoding="utf-8"))


def load_albums():  # [id, title, artist, year, genres, x, y]
    with gzip.open(DATA / "albums.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def text(n):
    return f"{n['title']} {n['artist']} {' '.join(n['genres'])}".lower()


def top_genres(h, k=4):
    c = collections.Counter(g for n in h["neighbours"] for g in n["genres"])
    return [g for g, _ in c.most_common(k)]


def filter_holes(holes, word=None):
    w = (word or "").lower()
    return [h for h in holes if not w or any(w in text(n) for n in h["neighbours"])]


def around(h, albums, k=12):
    """The k albums nearest the hole on the full map, leaving out its stored neighbours."""
    seen = {(n["title"], n["artist"]) for n in h["neighbours"]}
    albums = [a for a in albums if (a[1], a[2]) not in seen]
    # ponytail: linear scan of 100k points, ~0.1 s; a grid index if it is ever called in a loop
    return sorted(albums, key=lambda a: math.hypot(a[5] - h["x"], a[6] - h["y"]))[:k]


def near(albums, holes, query, k=3):
    q = query.lower()
    hits = [a for a in albums if q in f"{a[1]} {a[2]} {' '.join(a[4])}".lower()]
    if not hits:
        return [], None, []
    cx, cy = sum(a[5] for a in hits) / len(hits), sum(a[6] for a in hits) / len(hits)
    best = sorted(holes, key=lambda h: math.hypot(h["x"] - cx, h["y"] - cy))[:k]
    return hits, (cx, cy), [(h, math.hypot(h["x"] - cx, h["y"] - cy)) for h in best]


def line(n):
    return f"  {n['title']} / {n['artist']} ({n['year'] or '?'}) [{', '.join(n['genres'][:3])}]"


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    holes = load_holes()
    if argv[:1] == ["list"]:
        for h in filter_holes(holes, " ".join(argv[1:])):
            arts = list(dict.fromkeys(n["artist"] for n in h["neighbours"]))[:3]
            print(f"#{h['hole']:>2}  {', '.join(top_genres(h))}  |  {', '.join(arts)}")
    elif argv[:1] == ["show"] and len(argv) == 2:
        h = next((h for h in holes if h["hole"] == int(argv[1])), None)
        if not h:
            sys.exit(f"no hole #{argv[1]}; run: list")
        print(f"Hole #{h['hole']} at ({h['x']}, {h['y']}), novelty {h['novelty_pct']} %\nNeighbours:")
        for n in h["neighbours"]:
            print(line(n))
        print("Around it on the full map:")
        for a in around(h, load_albums()):
            print(line({"title": a[1], "artist": a[2], "year": a[3], "genres": a[4]}))
    elif argv[:1] == ["near"] and len(argv) > 1:
        hits, c, best = near(load_albums(), holes, " ".join(argv[1:]))
        if not hits:
            sys.exit("no album matches; try an artist name or a genre word")
        print(f"{len(hits)} albums match, centre ({c[0]:.2f}, {c[1]:.2f}). Nearest holes:")
        for h, d in best:
            print(f"  #{h['hole']}  distance {d:.2f}  {', '.join(top_genres(h))}")
    else:
        sys.exit(__doc__)


def selftest():
    n = lambda t, a, g: {"title": t, "artist": a, "year": 2000, "genres": g}
    holes = [{"hole": 1, "x": 0.0, "y": 0.0, "novelty_pct": 99.0, "neighbours": [n("A", "Raga Band", ["dub", "raga"]), n("B", "X", ["dub"])]},
             {"hole": 2, "x": 10.0, "y": 0.0, "novelty_pct": 98.0, "neighbours": [n("C", "Y", ["polka"])]}]
    albums = [["Q1", "Song", "Raga Band", 1990, ["dub"], 1.0, 0.0], ["Q2", "Other", "Z", 1991, ["polka"], 9.0, 0.0]]
    assert top_genres(holes[0])[0] == "dub"
    assert [h["hole"] for h in filter_holes(holes, "POLKA")] == [2] and len(filter_holes(holes)) == 2
    assert around(holes[1], albums, 1)[0][0] == "Q2"
    assert all(a[1] != "A" for a in around(holes[0], albums + [["Q3", "A", "Raga Band", 1990, [], 0.0, 0.0]]))
    hits, c, best = near(albums, holes, "raga band")
    assert len(hits) == 1 and c == (1.0, 0.0) and best[0][0]["hole"] == 1
    assert near(albums, holes, "nothing")[0] == []
    real = load_holes()
    assert real and all({"hole", "x", "y", "neighbours"} <= h.keys() for h in real)
    print("selftest ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else main(sys.argv[1:])
