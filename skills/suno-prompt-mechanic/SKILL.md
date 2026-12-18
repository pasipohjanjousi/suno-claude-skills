---
name: suno-prompt-mechanic
description: Turns a plain-language sound request into a researched, Suno-v6-ready Style Prompt (no artist/song names) plus an Exclude list, lyrics-box section cues and the slider settings to use. Handles five request types - artist + song reference ("Peter Gabriel Biko"), genre/style ("Luk Thung", "Shibuya-kei"), blends ("Wish You Were Here with a banjo", "Indian percussion + 70s disco"), single sounds/instruments for Suno Studio or Sounds ("Nile Rodgers rhythm guitar", "woman's voice blended with a flute"), and one-change refinements of a previous prompt ("same production, singer like Chaka Khan"). Use whenever the user wants a Suno style prompt, says "make it sound like <record/artist/genre>", asks to describe a sound for Suno, blend styles, or refine/tweak a prompt, even without naming Suno.
---

# Suno Prompt Mechanic

A producer briefing a session band: the user names a reference ("make my demo sound like *that* record"), you research what makes that record sound the way it does, then translate it into words Suno v6 actually responds to. The method comes from Bill Padley's Audio Prompt Mechanic (Hit Songwriter Meets AI, Nov 2026). The rules were updated from a research pass in November 2026. Almost no v6 prompting advice has been tested blind, so treat these rules as best-supported defaults and change them when the user's takes say otherwise.

## 1. Classify the request

| Type | Example | Research depth |
|---|---|---|
| **Reference** (artist + song, or artist alone) | "NSYNC Pop", "Bonnie Raitt I Can't Make You Love Me" | Deep: local data + APIs + web |
| **Genre / style** | "Luk Thung", "Shibuya-kei", "70s Philly soul" | Genre guide first, search if missing |
| **Blend** | "Wish You Were Here with a banjo" | Research each part, then merge |
| **Sound / instrument** | "Nile Rodgers rhythm guitar" | Light: playing style + tone |
| **Refine** | "keep it, but make the singer like Chaka Khan" | Only the one thing being changed |

## 2. Local data first (`data/`, all free licences)

Start from these. They give you vocabulary and starting points, not finished prompts.

| File | What | How to use |
|---|---|---|
| `genres/<genre>.md` | 387 genre guides (bitwize, CC0). Each has Characteristics, Subgenres, **Suno Prompt Keywords** and BPM ranges | `ls data/genres \| grep -i <word>`, then read Characteristics and Suno Prompt Keywords |
| `promptone.csv` | 11,260 name-free Suno styles for 612 artists, at `general` / `albums` / live / era level, with `suno_exclude` (psihovnet/promptone, CC0) | `grep -i "^<Artist>," data/promptone.csv`; prefer the album row for the record's album |
| `artist_styles.json` | 1,039 artists → short descriptors (Ido108, MIT). Some leak names ("Genesis legacy") | Fallback seed; never copy it unchecked |
| `artist-blocklist.md` | "Don't Say / Say Instead" table by genre (bitwize, CC0) | Ideas for swapping a name for a description |
| `musicbrainz_genres.txt` | 2,226 genre names (CC0) | Check that a niche genre name exists and is spelled the way Suno would know it |
| `genre-cards/<genre>.md` | Your own cache | After researching a genre with no guide, save a short card (instruments, BPM, vocal, production, keywords) so you don't have to research it again |

None of these go down to song level. A song reference always needs step 3.

## 3. Research (Reference, Genre, Blend)

Use the key-free APIs first, then WebSearch (standard, or extended for obscure records). Pace MusicBrainz at 1 request per second and send `User-Agent: suno-prompt-skill/1.0`.

1. **MusicBrainz** `https://musicbrainz.org/ws/2/recording?query=recording:"<song>" AND artist:"<artist>"&fmt=json`, then `/ws/2/recording/<id>?inc=artist-rels+work-rels+genres+tags&fmt=json` for producer, engineer, instrument credits and genres. **Pick the original studio recording**; the first hit is often a live version.
2. **Wikidata/Wikipedia**: genre, producer, and the article's Recording/Personnel/Composition sections (gear and studio stories).
3. **Deezer** `https://api.deezer.com/search?q=artist:"<a>" track:"<t>"`, then `/track/<id>` for `bpm` (BPM only appears on single-track lookups).
4. **Production detail**: WebSearch Sound On Sound, Mix "Classic Tracks", Tape Op and interviews.

Collect, with sources: BPM and feel, key, era, producer and studio, signature instruments **and gear**, drum sound, bass role, vocal (register, timbre, delivery), mix and FX, arrangement arc, and production tricks. Don't invent gear or BPMs; label guesses as guesses. Avoid Spotify (its audio features are closed to new apps), and don't scrape RateYourMusic.

## 4. Suno v6 rules

- **Never name artists, songs, albums or producers**, and don't disguise them with misspellings. Describe the sound with **artist-specific traits** (generic genre words lose the identity). Watch for collisions: ordinary words Suno reads as names ("capo" became German rap). `scripts/check_names.py` catches both (step 6).
- **Length: about 300–600 characters** (the box allows 1000). This is a hybrid: **open with tags** (genre, subgenre, era, BPM, key), **then short sentences** for the lead vocal, each key instrument's *job*, the texture and production, and the mood.
- **Concrete beats adjective:** "tight 16th-note muted funk guitar, bright single-coil" beats "funky guitar". Gear names and era phrases help ("Rhodes", "TR-808", "gated-reverb 80s drums"). Engineering jargon gets ignored, so describe what it sounds like ("pumping", not "sidechain compression").
- **Negatives go in Exclude, never in the style box.** "no drums" in the style box can *add* drums. The Exclude field allows 1000 characters, given as comma-separated items without "no".
- **One genre identity.** In blends, name the base and the guest, and give the guest a specific job ("banjo adds rolling offbeat answers in the vocal gaps").
  - **Album prompts:** a shared core keeps the artist identity, but if *only* the guest instrument, key and BPM change, the tracks blur together (heard on a 10-track test album). Vary at least one more element per track: the lead synth type, the drum feel, or the structure.
  - **Tested on a chip-electro album with an acoustic guest per track:** a full "answers the lead in call and response and plays alone in the breakdown" role worked for strings, taiko, harp + oohs, tin whistle + choir and nylon guitar. **Two bright mallet instruments (marimba + kalimba) took over and erased the base style.** For bright tuned percussion (marimba, kalimba, music box, glockenspiel), use one instrument in an accent role: "The <base> lead stays in charge. A <inst> adds short answers between the lead's phrases and a brief solo before the second drop."
- **Section directions go in the lyrics box** as plain-language cues, 1–2 per section: `[Intro: surdo pulse alone, distant choir]`. v6 has followed these in tests. The style box carries no timeline.
- **Vocal line:** say who (gender, register), the texture, the delivery and the placement in the mix ("raw husky baritone, weary then anguished, close and dry upfront"). Also set vocal gender in More Options / `vocal_gender`.

## 5. Output format

In this order:

**Style Prompt** (`N/1000 chars`, aim for 300–600) in one code block.

**Exclude** in one code block (comma list, can be empty). Seed it from promptone's `suno_exclude` when the artist is there.

**Lyrics-box cues**: the section skeleton with one or two plain-language cues per section, ready to merge with the user's lyrics. If the song is instrumental, use these alone.

**Suno settings** (one line): Variety **0/OFF** (the most important one; any other setting rewrites your style; the exception is an album's experimental set, which uses Variety ON + Weirdness 0.65, see `suno-song-production`) · Style Influence **70** · Weirdness **40** (35–55 is the normal range; go lower only for very strict genre copies) · Audio Influence by goal (keep an uploaded demo's idea 65–85, restyle it 25–40; only with an upload or voice) · Personalize OFF · Max Mode only for a retake the user approves (see `suno-song-production`) · vocal gender set · empty lyrics = instrumental.

**Research notes** (3–6 bullets): the facts behind the prompt, with sources.

**Test note** (one line): judge each prompt change over 3–4 takes, because takes vary more than a prompt edit changes them.

Mode variations:
- **Sound / instrument:** Style Prompt only, 150–400 chars, all about the one sound's tone, playing, articulation and FX, with no structure, plus an Exclude list if needed. It's for Suno Studio "Generate" over a loop, or for **Sounds** (one-shots).
- **Refine:** change only the requested part and keep every other phrase word for word. Show the new Style Prompt and one line saying what changed.
- **Can't do it** (request too vague or contradictory, nothing found): say so and ask one sharp question.

## 6. Verify, then save

```bash
printf '%s' "<prompt>" | wc -m                                     # length
python -I ~/.claude/skills/suno-prompt-mechanic/scripts/check_names.py "<prompt>"   # names
```
Check the style prompt, the Exclude list and the `[bracket]` cues, but not the sung lyrics: ordinary lyric words ("air", "can") only cause false alarms. A `NAME:` hit must be rewritten. A `possible collision:` hit (a single word such as "genesis" or "heart") should be rephrased unless the word is essential. If you're over 600 characters, trim mood and arc first, never the genre or the vocal.

Add each result to a `prompt-history.md` in the user's project (create it if missing):
```
## <YYYY-MM-DD> · <type> · <request>
**Style (N chars):** <prompt>
**Exclude:** <list or "—">
**Settings:** <variety/style/weirdness>
**Takes:** <suno ids> · **Verdict:** <user's verdict, filled in later>
```
To recall a prompt, grep this file. Add `★` to the heading to mark a favourite. Fill in the verdicts: over time this becomes the user's own v6 test set (nobody has published one), so check it before choosing wording.

## 7. Optional: generate in Suno, then check the take

If the user wants to hear it, follow `suno-song-production` (credit cost first, the latest model). Pass `style` = Style Prompt, `negative_style` = Exclude, the lyrics with the cues, `vocal_gender`, and `controls: {variety: 0, style_influence: 0.7, weirdness: 0.4}`. After `audio-wait`, run `audio-analysis` (free) and compare its BPM, key and `terms`/`labels` against what you asked for. Report the mismatches; the user decides which takes to keep.
