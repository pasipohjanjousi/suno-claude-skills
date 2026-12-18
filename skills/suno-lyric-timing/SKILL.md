---
name: suno-lyric-timing
description: Use when a lyric video, karaoke captions, a Short with sung lines on screen, or cue times need exact line or word timings for a song made with Suno - instead of Whisper. Also when Whisper mishears a hook or lumps lines, or when the user says "time the lyrics", "sync the captions", "the lyrics are off".
---

# Suno lyric timing

Suno's `audio-lyrics-alignment` (free, read-only) gives the time every word is sung, for the song's Suno clip id. `scripts/suno_align.py` turns it into caption files, using the **approved lyric file's** text only.

**Measured against a vocal stem:** Suno was right on every clear onset where Whisper was 0.5–0.7 s early, and Whisper had matched one bridge line to the intro, 152 s off. Suno's own weak spots are line starts right after its tags ("[female]") and after a stretched last syllable. The script handles both: the word after a tag starts at the tag, and those suspect starts snap to the vocal-stem onset.

## Files it reads and writes

- **Lyric file:** a Markdown file with the approved lyrics. Section tags in square brackets (`[Verse]`, `[Chorus]`) and headings are skipped; every other non-empty line is one sung line.
- **Output** (`<stem>` is any path prefix you choose, e.g. `songs/03`):
  - `<stem> lines.json`: `[[start, end, line], ...]`, for a video or caption builder;
  - `<stem> cues.txt`: `mm:ss.xx  line`, one per line;
  - `<stem> words.txt`: `start word` per approved word (full path only).

## Steps

1. **Clip id:** the kept take's id. The id must be the clip your audio file was downloaded from. A cover or an edit made on suno.com is a different clip with its own id.
2. **Alignment:** call `audio-lyrics-alignment` with the id.
   - If it reads `processing`, poll again. An older library song can take up to 10 minutes.
   - Meanwhile do step 4.
   - `unavailable` is final: fall back to Whisper for that song.
3. **Save it** as a JSON file (for example `songs/03 suno alignment.json`):
   - **Short path (default):** if the clip's lyrics have no singer tags ([male], [female]) and as many sung lines as the approved file, save one pair per line: `[[start of the line's first word, end of its last word], ...]`. It saves retyping every word.
   - **Full path:** otherwise copy every token as `[[word, start_s, end_s], ...]`, line breaks (`\n`) and brackets included. Also use it when the short path stops with a line-count error.
4. **Vocal stem** (full path only): the script uses it to fix suspect starts. Make one with demucs:
   ```
   python -m demucs -n htdemucs --two-stems vocals -o stems "<song>.wav"
   ```
   It writes `stems/htdemucs/<song>/vocals.wav` (about 35 s a song on a GPU).
5. **Run** (any Python with numpy):
   ```
   python -I ~/.claude/skills/suno-lyric-timing/scripts/suno_align.py "<alignment.json>" "<lyrics.md>" "<stem>" ["<vocals.wav>"]
   ```
   It prints the word match % and a `CHECK` list (full path), or `short path: N lines` (no stem snap: look for late captions on a few video frames).
6. **Read the result:**
   - **Matched words under ~85 %:** the lyrics in Suno differ from the approved file (another draft, a cover). Stop and tell the user which file the song was made from.
   - **`CHECK` lines:** lines with a guessed time. Usually these are backing parts in parentheses packed into one token, an intro count-in, or speaker labels. Check them on a few video frames.
7. Never overwrite a `lines.json` that a finished video used. Write the new one under another stem, or ask first.

`python suno_align.py --selftest` checks the parser.

## What not to do

| Mistake | Instead |
|---|---|
| Putting the alignment's own text on screen | The approved lyric file's lines only; the alignment gives times |
| Checking a disputed time with `audio-listen` | It quotes the same alignment back. Check the vocal-stem loudness around the time instead |
| Running the full path without the vocal stem | Lines after a Suno tag can land up to 9 s late; give the stem |
| Snapping every line to an onset | Only the suspect lines; inside continuous singing a small dip is not a line start (the script requires a real gap) |
| Using the timings with a trimmed or re-edited audio file | Check the file length equals the clip length; a mastered copy of the same length keeps the timing |
