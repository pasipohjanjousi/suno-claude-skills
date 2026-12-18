---
name: suno-song-production
description: Use when making songs with Suno through the Suno MCP server - generating takes for an album, EP or single, writing Suno lyrics or structure scripts, style prompts and controls, retakes, Max Mode, fixing or remixing part of a take (Replace Section, extend, covers, sounds, stems), picking takes, downloading audio, or Suno cover images. Also when the user says "make the songs for the EP", "generate track 3", "new takes", "redo it in Max Mode", "it has no wow", "fix the ending", even if Suno is not named.
---

# Suno song production

Songs come from the Suno MCP server (`mcp__suno__*`). Credits are real money, and a take made without the project's recipe is a wasted take. So: **load the recipe, quote the cost, then generate.**

## 1. Before any generation (every session)

1. Read the project's notes: its plan, its status, and any saved Suno styles from earlier takes. Earlier releases in the same series hold the working styles and controls.
2. **Find the recipe.** A series with kept takes → copy the style and controls of those takes. A new project with no takes yet → build the style with the `suno-prompt-mechanic` skill from the user's reference, then show it to the user before generating.
3. `account-usage`: credits left and `allowed_models`.
4. **Sung words:** ask "do you have the lyrics, or shall I draft a structure script?" Never put transcribed text or plan teasers into the lyrics.
5. Post the plan as a table (track, role, title, style, controls, takes) **with the total credit cost**, and wait for a go.

## 2. Generation rules

| Rule | Value |
|---|---|
| Model | the latest the account allows (`v6.1` at the time of writing); set `model` on every call, or it falls back to an older default |
| Cost | 1 `audio-create` = 2 takes = 10 credits (normal mode, at the time of writing) |
| Single song | 1 call = 2 takes |
| Whole album or EP | 4 takes per song: set 1 = 2 takes with the recipe controls; set 2 = 2 **experimental** takes, same lyrics and style, `weirdness: 0.65` + `variety: 1` |
| Extra round | if no take in round 1 reaches wow 5, one extra request is allowed, with any settings: a cover, a wild model, a different arrangement |
| Max Mode | never on the first generation. Only for a retake after a miss, after the user says yes. Quote its cost from `account-usage` first |
| Voice | `voice_id` + `controls.audio_influence` ≈ 0.30 (the voice must be in `voices-list`) |
| Downloads | 1 download credit each: call `audio-download` without `confirm`, ask the user about `requires_credit`, and only then `confirm: true` |
| Visuals | `image-create` for covers and keyframes (image-4 = 50 Visuals credits for 2 images). Avoid `video-create`: it is priced per second |
| Steering toward a sound | the MCP can't send inspiration samples; make a cover (`audio-covers-create`) of a kept track instead |

Call shape (custom mode):
```
audio-create  model:"v6.1"  title:"<title>"  style:"<style string>"  lyrics:"<structure script>"
              voice_id:"<id>"  controls:{style_influence:0.65, weirdness:0.50, audio_influence:0.30, variety:0}
              duration:210  duration_strict:false
```
Custom mode = `lyrics` + `style`, never `description` (a 400 error). Pure instrumental: `instrumental: true` and no voice (a voice always sings).

## 3. If a Short will ride the song

For an illusion or gameplay Short, write the song for it: a hypnotic intro of 8–12 bars with **no changes** (the viewer's task time), one riser bar, then a hard drop exactly where the payoff lands. Let the outro bring the intro motif back so the Short loops. Tags: `[Intro | Hypnotic | No Changes | 8 Bars] [Build | 1 Bar Riser] [Drop | Hard 808] ... [Outro | Intro Motif Returns]`.

The octave lift (see section 5) is the payoff for most Shorts: start the clip 10–20 s before it, land the reveal on the lift's first beat, and never open on the lift itself.

## 4. After the takes

1. `audio-wait`, then the **`suno-take-review`** skill (free analysis + one listen check against the brief, a table for the user). The analysis section starts are the drop times for Shorts.
2. **The user picks the takes.** Don't download or delete anything before that. Offer to add each pick to the project's Suno playlist (`playlists-add-clips`).
3. Missed? Propose a fix first (Replace Section, a cover, style wording), then a Max Mode retake as a separate yes/no.
4. Record every kept take (title, Suno id, model, controls, style) in the project's notes, and save the lyrics or script verbatim.
5. Downloads (after the user approves the credits). Mastering writes **new** files; the Suno originals are never overwritten.

## 5. Production tricks (tested over several albums)

**Write the arrangement into every script.** v6.1 follows arranging moves far better than mood words. Every song needs one clear **tension → release → ending**:
- tension: `[Drop | Drums And Bass Out 1 Bar]`, `[Build | 1 Bar Riser]`
- release: `[Theme Returns | Octave Higher | New Counter-Melody On <instrument>]`
- ending: `[Outro | Final Band Hit | <motif> | Fade]`

Also list the full form (intro, theme A, theme B, breakdown, solo, theme A returns, outro) and send `duration` with `duration_strict: false`: without both, v6.1 often stops at 1:00–2:00.

**Songcraft rules:**
- **Hook first:** write a 7–12 s hook (a sung line, or a riff for instrumentals) before the rest, with a common melodic shape (rise then fall) plus one surprise (an unexpected leap or a run of repeated notes). That is what earworms share (Jakubowski et al. 2016).
- **Hook early:** the first hook lands by **0:15**. Long atmospheric intros only on album openers or songs written for an illusion Short.
- **Repetition:** at least **3 choruses** (or 3 statements of the main theme), with the chorus words **identical** under every chorus tag, so the melody repeats too.
- **Variety 0** whenever the style must stay exactly as written (album consistency, a changed core sound). Variety 1 rewrites the style string: only for the experimental set.
- **Only established tags:** Intro, Verse, Pre-Chorus, Chorus, Bridge, Outro, Instrumental Break, Guitar Solo, Drum Break, Build, Fade Out, Big Finish, plus `|`-joined cues inside them. Suno may sing an unknown tag as words. End with `[Outro] [Fade Out]` or `[Big Finish]`, not a bare `[End]`.
- **Style box order:** genre (subgenre + era) → mood → instruments → vocal → tempo/key. Exclude narrows the lane and never contradicts the style.
- **One voice per vocal artist:** use a saved voice (`voices-list`) or a Persona so the voice stays the same across an album.

**Originality comes from the core, not from extra instruments.** Adding new sounds on top (a theremin lead, alert tones) did not make takes sound less generic. Changing the core did: name the groove ("broken swung halftime drums"), the bass ("fretless bass, no sequenced bass") and the harmony ("chromatic chord shifts"), and put the stock elements in Exclude ("arpeggiator, sequenced bass, four-on-the-floor, four-chord loop"). Use Variety 0, or the core changes get rewritten away. A side effect: breathy choir-like synth pads, which kept appearing even with "choir" excluded, went away too.

**Fix a take instead of regenerating it:**

| Trick | Call | When |
|---|---|---|
| **Replace Section** | `audio-create` simple mode: `reference_audio_ids: [<take>]` + `description` naming the song by title, the part to keep ("keep everything up to 1:20 exactly"), and the new arrangement moves; no `style`/`lyrics`/`duration` | a flat middle, a weak peak or ending. One "good but no wow" opener got a 1-bar drop + riser → octave lift + brass counter-melody → final hit, and went from "good, but no wow" to wow 5 for 10 credits. Ask for one change per call: a request with two changes came back as two songs, one change each |
| **Wild → v6.1 cover** | first takes on a wild model, then `audio-covers-create` on v6.1 from the liked wild take | the wild model finds bolder ideas, the cover cleans the sound and keeps the melody. Covers lean back toward Suno's default sound, so they can smooth away a deliberately unusual core |
| **Extend** | `audio-extensions-create` from a time | a good take that ends too soon, or to add a real outro |
| **Max Mode cover** | the cover with `max_mode: true` | only the final pick, after the user says yes |

**Building blocks:**

| Trick | Call | Use |
|---|---|---|
| **Sounds** | `sounds-create` | a recurring motif made once (a station chime, a bell) and reused in every track, video and Short |
| **MIDI score** | `midi-upload-create` / `-complete`, then `audio-create` with `midi_upload_id` | one hook melody that returns across a concept album |
| **Stems** | `audio-stems-create` | hook-only Shorts, per-stem visuals (demucs locally is free) |
| **Mashup** | `audio-mashups-create` | mix videos, crossover tracks |

Before a full album, quote these as options in the plan (which tracks get a Replace Section pass, which motifs come from Sounds), with their credits.

## Common mistakes

| Mistake | Instead |
|---|---|
| Omitting `model` (it falls back to an older default) | Always set the latest |
| Max Mode because "it sounds better" | Normal first; Max only for a retake the user approved |
| `confirm: true` on a download without asking | Ask, every time |
| Lyrics on screen taken from the Suno script or a transcription | The user's approved lyrics only |
| A whole new generation because one part of a liked take is weak | Replace Section on that take |
| Style words like "epic, powerful" to get a big moment | Arranging moves in the script: drop, riser, octave lift, counter-melody, final hit |
| Adding instruments to make a take less generic | Change the core (groove, bass, harmony) with Variety 0 |

Related skills: `suno-prompt-mechanic` (a style from a reference), `suno-take-review` (check takes before listening), `suno-lyric-timing` (caption times).
