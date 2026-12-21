"""Suno lyric alignment -> the approved lyric lines with times, in the same files the video builders already read.

  suno_align.py ALIGNMENT.json LYRICS.md OUT_STEM [VOCALS.wav]      e.g. "songs/03"
    ALIGNMENT.json  the audio-lyrics-alignment result as returned ({"words": [{"word", "start_s", "end_s", ...}]}),
                    or a compact list [[word, start_s, end_s], ...]
    LYRICS.md       the approved lyric file (the only text that may go on screen)
  writes  OUT_STEM lines.json  [[start, end, line], ...]   (same format as time_lyrics.py)
          OUT_STEM words.txt   "start word" per approved word  (same format as whisper_cues.py)
          OUT_STEM cues.txt    "mm:ss.xx line" per line
    VOCALS.wav      optional vocal stem (demucs): each line start is snapped back to where the voice comes in
  prints  matched words, and every line whose timing is a guess (check those by ear or on a QA sheet)
  suno_align.py --selftest

Why a script: Suno's tokens are sub-word pieces ("jo" + "ins"), a line break sits inside a token ("\\nThe"), its own
tags come through as words ("[male]", "[fem" "a" "l" "e"), and a word at a section start can stretch over the whole
instrumental before it ("Sund" 3.2 s). Measured on a real song (vocal stem): inside lines it is right, but line starts
are often late, by 1-2 s right after one of its tags ("[female]" ate the phrase, the line landed 9 s late) and when the
last syllable of the line before stretches into the next. So: rebuild words, drop tags (the word after a tag starts at
the tag), distrust long spans, match to the approved text, snap line starts to the vocal onset."""
import difflib
import json
import re
import sys
from pathlib import Path

LONG = 1.2          # a single word sung longer than this is usually a span stretched over silence: trust only its end
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())


def tokens(data):
    if isinstance(data, dict):
        data = data.get("words", [])
    return [(t["word"], float(t["start_s"]), float(t["end_s"])) if isinstance(t, dict) else (t[0], float(t[1]), float(t[2]))
            for t in data]


def suno_words(toks):
    """Merge sub-word tokens into words: [text, start, end, sure]. A token that starts with whitespace starts a word;
    words packed into one token (around a line break) share its span, so only the last of them keeps it."""
    words, tag, tag_start = [], 0, None
    for text, s, e in toks:
        parts = re.split(r"(\s+)", text)
        first = True
        for p in parts:
            if not p:
                continue
            if p.isspace():
                first = False
                continue
            if "[" in p and tag == 0:
                tag_start = s
            tag += p.count("[")
            keep = tag == 0
            tag = max(0, tag - p.count("]"))
            if not keep or "]" in p:
                first = False
                continue
            if first and words and not text[:1].isspace():
                words[-1][0] += p                       # glue a sub-word piece to the word before
                if norm(p):                             # bare punctuation (", come") must not stretch the word to the token's end
                    words[-1][2] = e
                    words[-1][5] = s
            else:
                words.append([p, s if tag_start is None else min(s, tag_start), e, True, tag_start is not None, s])
                tag_start = None                          # the tag's span is where this word is really sung
            first = False
        packed = [w for w in words if w[1] == s and w[2] == e]
        for w in packed[:-1]:
            w[3] = False                                 # shared span: unknown, interpolate it
    for w in words:
        if w[2] - w[1] > LONG and not w[4]:
            w[1] = w[2] - 0.5                            # stretched over the gap before it: keep the end
    return [w for w in words if norm(w[0])]


def lyric_lines(md):
    out, code = [], "```" in md
    inside = not code
    for l in md.splitlines():
        if l.strip().startswith("```"):
            inside = not inside
            continue
        if not inside or l.startswith("#") or l.startswith("*"):
            continue
        l = re.sub(r"\[[^\]]*\]", "", l).strip()
        if l:
            out.append(l)
    return out


def align(toks, lines):
    sw = suno_words(toks)
    lw = [(i, norm(w)) for i, l in enumerate(lines) for w in l.split() if norm(w)]
    t = [None] * len(lw)
    late = set()                                     # Suno word indices whose start may be late
    for b, w in enumerate(sw):
        if w[4] or (b and sw[b - 1][2] - sw[b - 1][5] >= 0.6):    # after a tag, or after a stretched last syllable
            late.add(b)
    src = [None] * len(lw)
    sm = difflib.SequenceMatcher(None, [w for _, w in lw], [norm(w[0]) for w in sw], autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            if sw[b + k][3]:
                t[a + k] = (sw[b + k][1], sw[b + k][2])
                src[a + k] = b + k
    known = [k for k, v in enumerate(t) if v]
    guessed = set()
    for k in range(len(t)):
        if t[k] is None:
            lo = max([j for j in known if j < k], default=None)
            hi = min([j for j in known if j > k], default=None)
            if lo is not None and hi is not None:
                s = t[lo][1] + (t[hi][0] - t[lo][1]) * (k - lo) / (hi - lo)
                t[k] = (s, s + 0.3)
                guessed.add(lw[k][0])
    out, flags, suspect = [], [], set()
    for i, l in enumerate(lines):
        ks = [k for k, (li, _) in enumerate(lw) if li == i and t[k]]
        sure = [k for k in ks if src[k] is not None]           # start at the first sung word, not a speaker label like (Singer 2)
        if ks:
            k0 = sure[0] if sure else ks[0]
            out.append([round(t[k0][0], 2), round(t[ks[-1]][1], 2), l])
            if sure and src[k0] in late:
                suspect.add(len(out) - 1)
            if i in guessed:
                flags.append(i)
        else:
            flags.append(i)
    orig = [w for l in lines for w in l.split() if norm(w)]
    words = [(t[k][0], orig[k]) for k in range(len(lw)) if t[k]]
    return out, words, len(known), len(lw), flags, suspect


def snap(out, vocals, suspect):
    """Move each suspect line start (after a Suno tag or a stretched syllable) back (never forward, at most 1.6 s, not before the previous line's start) to the
    strongest vocal onset: a >= 8 dB rise between 0.1 s windows, out of a real gap (<= -35 dB in the 0.3 s before).
    Inside continuous singing there is no gap, and the Suno time is kept."""
    import subprocess
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(vocals), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    hop = 1600
    db = 20 * np.log10(np.sqrt(np.add.reduceat(a[: len(a) // hop * hop] ** 2, np.arange(0, len(a) // hop * hop, hop)) / hop) + 1e-9)
    moved = 0
    for k, row in enumerate(out):
        if k not in suspect:
            continue
        s = row[0]
        lo = max(s - 1.6, out[k - 1][0] + 0.3 if k else 0.0)
        best, at = 8.0, None
        for i in range(int(lo / 0.1) + 1, min(len(db), int((s + 0.1) / 0.1) + 1)):
            rise = db[i] - db[i - 1]
            if rise >= best and db[max(0, i - 3):i].min() <= -35:
                best, at = rise, i * 0.1
        if at is not None and at < s - 0.15:
            row[0] = round(at, 2)
            moved += 1
    return moved


def short_path(data, lines):
    """[[start, end], ...] one pair per sung line -> [[start, end, line]]; None for a full token list."""
    if not (isinstance(data, list) and data and isinstance(data[0], list) and len(data[0]) == 2):
        return None
    assert len(data) == len(lines), f"{len(data)} time pairs for {len(lines)} lyric lines: use the full path"
    return [[float(s), float(e), l] for (s, e), l in zip(data, lines)]


def main(ap, lp, stem, vocals=None):
    data = json.loads(Path(ap).read_text(encoding="utf-8"))
    lines = lyric_lines(Path(lp).read_text(encoding="utf-8"))
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    out = short_path(data, lines)
    if out is not None:                               # one [start, end] per sung line: no word matching, no stem snap
        Path(f"{stem} lines.json").write_text(json.dumps(out, indent=0, ensure_ascii=False), encoding="utf-8")
        Path(f"{stem} cues.txt").write_text("".join(f"{int(s // 60):02d}:{s % 60:05.2f}  {l}\n" for s, _, l in out), encoding="utf-8")
        print(f"short path: {len(out)} lines")
        return
    toks = tokens(data)
    out, words, known, total, flags, suspect = align(toks, lines)
    moved = snap(out, vocals, suspect) if vocals else 0
    Path(f"{stem} lines.json").write_text(json.dumps(out, indent=0, ensure_ascii=False), encoding="utf-8")
    Path(f"{stem} words.txt").write_text("".join(f"{s:.2f} {w}\n" for s, w in words), encoding="utf-8")
    Path(f"{stem} cues.txt").write_text("".join(f"{int(s // 60):02d}:{s % 60:05.2f}  {l}\n" for s, _, l in out), encoding="utf-8")
    print(f"{len(out)}/{len(lines)} lines, {known}/{total} words matched ({100 * known / max(1, total):.0f} %)"
          + (f", {moved} of {len(suspect)} suspect line starts snapped to the vocal onset" if vocals
             else f", no vocal stem: {len(suspect)} suspect line starts not snapped"))
    for i in flags:
        print(f"  CHECK line {i + 1}: {lines[i]}")


def selftest():
    toks = [("Rise\n\nSund", 3.2, 5.68), ("a", 6.2, 7.3), ("y", 12.95, 13.41), (" morning", 13.41, 13.84),
            ("\nThe", 18.3, 18.46), (" river", 18.46, 18.9), (" jo", 18.9, 19.0), ("ins", 19.0, 19.3),
            ("\n\n[fem", 19.5, 19.7), ("a", 19.7, 19.9), ("l", 19.9, 20.6), ("e", 20.6, 21.0), ("] Bring", 28.4, 28.8),
            (" your", 28.8, 29.0), (" coat", 29.0, 29.4)]
    sw = suno_words(toks)
    assert sw[6][1] == 19.5                                          # "Bring" after the [female] tag starts at the tag
    assert [w[0] for w in sw] == ["Rise", "Sunday", "morning", "The", "river", "joins", "Bring", "your", "coat"], sw
    assert sw[0][3] is False and sw[1][3] is True                   # packed word is unsure; the last one keeps the span
    assert abs(sw[1][1] - (13.41 - 0.5)) < 1e-6                     # "Sunday" stretched 3.2 -> 13.41: keep only the end
    md = "# T\n```\n[Verse]\nSunday morning\nThe river joins\n[Outro]\nBring your coat\n```\n"
    out, _, known, total, flags, _ = align(toks, lyric_lines(md))
    assert [l for _, _, l in out] == ["Sunday morning", "The river joins", "Bring your coat"], out
    assert out[1][0] == 18.3 and out[2][0] == 19.5 and known == total and not flags, (out, flags)
    assert short_path([[1, 2], [3, 4], [5, 6]], lyric_lines(md))[2] == [5.0, 6.0, "Bring your coat"]
    assert short_path([("x", 1.0, 2.0)], lyric_lines(md)) is None
    sw = suno_words([("Grand", 117.97, 118.73), (" open", 118.74, 118.82), ("ing", 118.82, 119.38), (", come", 120.29, 120.46)])
    assert sw[1][0] == "opening," and sw[1][1] == 118.74, sw          # a comma packed with the next word must not stretch "opening"
    try: short_path([[1, 2]], lyric_lines(md)); raise SystemExit("line-count check missing")
    except AssertionError: pass
    print("selftest ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else main(*sys.argv[1:5])
