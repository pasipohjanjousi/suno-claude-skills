# Suno skills for Claude Code

Five Claude Code agent skills for making AI music with Suno through the official Suno MCP server: album ideas from the gaps in a map of 102,000 albums, style prompts without artist names, song generation with credit quotes, a free take review before you listen, and exact lyric timing for lyric videos. They cover the whole loop:

0. **Idea** · find an album nobody has made yet, from a hole in the music map.
1. **Style** · turn a reference ("make it sound like that record") into a Suno style prompt.
2. **Generate** · make takes with the arrangement written into the script, and quote the credit cost first.
3. **Review** · check every take against its brief for free before you listen.
4. **Time** · get exact lyric line times for captions and lyric videos.

They grew out of producing several albums with Suno in Claude Code, one generation round at a time. Every rule in them comes from takes that worked or failed.

**Made with these skills:** North Arrow, Null Island, Duskglass and Devil on the Backbeat, all on the Spotify profile [Pohjakosketus](https://open.spotify.com/artist/3v5FYTeavOqPXa5Tkf4SMY). YouTube: [@music.Pohjakosketus](https://www.youtube.com/@music.Pohjakosketus) · [@NORTHARROW.synthwave](https://www.youtube.com/@NORTHARROW.synthwave). Suno: [@pohjakosketus](https://suno.com/@pohjakosketus). Real takes, tables and costs: [showcase](docs/showcase.md).

## The skills

| Skill | What it does | Costs |
|---|---|---|
| [music-gap-finder](skills/music-gap-finder/SKILL.md) | Finds holes in a map of 102,000 albums (placed by their Wikipedia descriptions) and turns one into an album concept: what it blends, what it must not copy, a working title and a sound line. Data included, standard-library Python | free |
| [suno-prompt-mechanic](skills/suno-prompt-mechanic/SKILL.md) | Researches a reference record, genre or blend and writes a 300–600 character style prompt with no artist names, an Exclude list, section cues and slider settings. Ships with 387 genre guides and 11,000 name-free artist styles | free (web research) |
| [suno-song-production](skills/suno-song-production/SKILL.md) | Plans and generates takes: model, controls, structure scripts with tension → release → ending, Replace Section to fix a weak peak, covers, extends, Max Mode rules | Suno credits, always quoted first |
| [suno-take-review](skills/suno-take-review/SKILL.md) | Pre-screens every take with Suno's free analysis and one listen check: BPM, key, must-hear instruments, artefacts, ending, hook and wow scores, in one table | free |
| [suno-lyric-timing](skills/suno-lyric-timing/SKILL.md) | Turns Suno's word alignment into line times for captions (`lines.json`, `cues.txt`), with a script that fixes Suno's late line starts from the vocal stem | free |

## What you need

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview)
- The Suno MCP server, connected to your Suno account:
  ```
  claude mcp add --transport http suno https://api.suno.com/mcp
  ```
  Then run `/mcp` in Claude Code and sign in to Suno.
- Python 3 with numpy, for `suno_align.py`.
- Optional: [demucs](https://github.com/facebookresearch/demucs) for vocal stems.

## Install

**As a plugin** (Claude Code 2.1.275 or later), one line in Claude Code:

```
/plugin install suno-skills --marketplace pasipohjanjousi/suno-claude-skills
```

On older versions, add the marketplace first, then install:

```
/plugin marketplace add pasipohjanjousi/suno-claude-skills
/plugin install suno-skills@suno-claude-skills
```

**Or by hand:** copy the folders in `skills/` into your skills folder:

```
# macOS / Linux
cp -r skills/* ~/.claude/skills/

# Windows (PowerShell)
Copy-Item -Recurse skills\* $HOME\.claude\skills\
```

Claude Code loads them on the next start. Use them in plain words: "write a Suno style like a 1970s Philly soul record", "generate track 3, 4 takes", "check the takes", "time the lyrics for song 2".

## How they work together

```
music map hole ──► music-gap-finder ──► album concept + sound line
                                            │
                                            ▼
reference ──► suno-prompt-mechanic ──► style + Exclude + section cues
                                            │
                                            ▼
plan + credit quote ──► suno-song-production ──► takes
                                                   │
                                                   ▼
                     suno-take-review ──► table: listen first / maybe / skip
                                                   │
                         you pick by ear ◄─────────┘
                                │
                                ▼
          suno-song-production (Replace Section, cover, extend) if it needs a fix
                                │
                                ▼
          suno-lyric-timing ──► caption times for the lyric video
```

## Rules the skills keep

- **Credits are quoted before every paid call**, and downloads need your yes each time.
- **You pick the takes.** The review sorts and flags; it never deletes, downloads or retakes on its own.
- **No artist or song names in prompts.** The prompt mechanic checks every prompt against a list of artist names.
- **Suno originals are never overwritten.** Masters and fixes go to new files.

## What the tests showed

- **Arranging moves beat mood words.** "Drums and bass out for 1 bar, riser, theme returns an octave higher with a brass counter-melody, final band hit" took an album opener from "good, but no wow" to wow 5 with one Replace Section call (10 credits). [See the takes](docs/showcase.md#1-from-good-but-no-wow-to-wow-5).
- **Originality comes from the core sound.** Extra instruments on top did not make takes less generic. Changing the groove, bass and harmony did, with Variety at 0 so Suno doesn't rewrite the style.
- **The free listen check finds what tags miss**, such as a requested instrument that is barely audible, or a "choir" that appears even when excluded.
- **Suno's word timing beats Whisper for captions** on clear onsets. Its weak spot is line starts after its own tags, which the script snaps to the vocal stem.

## Data credits

The prompt mechanic bundles free data from [psihovnet/promptone](https://github.com/psihovnet/promptone) (CC0), [Ido108/suno-artist-to-style](https://github.com/Ido108/suno-artist-to-style) (MIT), [bitwize-music-studio/claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills) (CC0) and [MusicBrainz](https://musicbrainz.org) (CC0). Its method follows Bill Padley's Audio Prompt Mechanic. Details: [SOURCES.md](skills/suno-prompt-mechanic/data/SOURCES.md).

The gap finder's album facts come from [Wikidata](https://www.wikidata.org) (CC0). Map positions are derived from Wikipedia descriptions; no Wikipedia text ships. Details: [SOURCES.md](skills/music-gap-finder/data/SOURCES.md).

## Licence

MIT, see [LICENSE](LICENSE). The bundled data keeps its own licences.

This project is not affiliated with Suno.
