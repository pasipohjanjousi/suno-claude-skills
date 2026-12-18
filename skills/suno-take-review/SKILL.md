---
name: suno-take-review
description: Use when new Suno takes are finished and need checking before the user listens - a generation round for an album, EP or single, retakes, covers, Max Mode takes, or "check the takes", "which take is best", "did it get the steel guitar / the chop / the cowbell", "is the instrumental really instrumental".
---

# Suno take review

A free pre-screen of every take against the song's brief, so the user only listens to the takes that pass. It uses two Suno MCP tools, both free and read-only:
- **`audio-analysis`** measures the take: BPM, key, sections, beats, `terms` and `labels`.
- **`audio-listen`** answers a question about the take in words, ending in a JSON block. It catches what tags miss. In one test the tags said "blues, raspy, hand claps" and looked fine, but only the listen check said the requested pedal steel was not clearly audible.

**The user still picks.** This review only sorts and flags takes. Never download, delete or retake because of it without asking.

## Steps

1. **Brief per song.** Take it from the song's plan and the style that was used. Note:
   - instruments that must be heard;
   - voice (female, duet, instrumental) and the hook, chop or callback that must be audible;
   - BPM and key if planned;
   - length range;
   - for a Short or a clip, the drop window.
2. **Analysis** for every take (`audio-analysis`): poll while `processing`.
   - Library songs analyse 5 at a time.
   - BPM can come out half or double the planned tempo. Compare against the planned value ×½ and ×2 before failing it.
3. **Listen** only to takes that pass step 2 (planned key and BPM ×½/×1/×2, length in range, no vocals tagged on an instrumental), plus at most one borderline take. One `audio-listen` per take, with every question in it; no follow-up listen on the same take unless the user asks. Ask all of them first, then read each answer once with `audio-listen-wait`. At most 5 questions can wait at once, and 200 a day. Ask exactly this shape, filled from the brief:
   ```
   Check this take against its brief: <genre>, <voice>, <must-hear instruments>, <hook/chop>.
   Is each element clearly audible? Are the lyrics intelligible? Any artefacts (garbled words, abrupt ending, fade-out, long silence)?
   End with a JSON block with fields: bpm, key, vocals_present (bool), <one bool per must-hear element>, intelligible (1-5), artefacts (list of strings with mm:ss), ending (clean|fade|abrupt), hook (1-5), wow (1-5: how strong the peak is), originality (1-5: 1 = generic genre stock, 5 = distinctive; give the reason).
   ```
   For an instrumental, ask `vocals_present` and where any voice is heard. The analysis tagger often hears vocals in dense synths, so the listen answer decides.
4. **Table for the user**, one row per take, passing takes first:

   | Take | Length | BPM | Key | Must-hear ✓/✗ | Intelligible | Artefacts | Ending | Drop / chorus | Hook / Wow / Orig | Verdict |
   |---|---|---|---|---|---|---|---|---|---|---|

   - **Verdict:** `listen first`, `maybe` or `skip`, plus the one reason.
   - **Drop / chorus:** the first repeated section start from `sections`, for Shorts windows.
   - **Originality is a weak score.** In tests it rated almost every take 1–2 and changed with the question's wording more than with the music. Report it, say so, and let the user's ear decide.
5. **Record it.** Append the table to the project's takes log (for example `takes.md` next to the lyrics) under the round's heading, with the date and the take ids.
6. **A take that misses the brief:**
   - Propose the fix: style wording, controls, or a cover at audio influence ~0.75 to keep a liked theme.
   - Offer a Max Mode retake as a separate yes/no (`suno-song-production`).

## What not to do

| Mistake | Instead |
|---|---|
| Trusting `terms`/`labels` alone for an instrument | Ask the listen check about it by name |
| Using `audio-listen` for exact times (line starts, drops) | Times come from `audio-analysis` sections/beats or `suno-lyric-timing`; the listen check quotes the alignment back |
| Skipping a take because the BPM is half the plan | Compare ×½ and ×2 first |
| A second listen for one more score (originality, notes, MIDI) | Put every question in the first listen; MIDI and note transcription from the listen check proved unreliable |
| Ranking by your own taste | Rank by the brief; the user decides by ear |
