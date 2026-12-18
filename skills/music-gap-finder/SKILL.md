---
name: music-gap-finder
description: Finds an album idea nobody has made yet. Uses a map of about 102,000 albums (placed by their Wikipedia descriptions) and its holes, the places where no album sits but albums of different genres surround it. Turns a hole into an album concept (what it blends, what it leans toward, what it must not copy, a working title and a sound line) and hands it to suno-prompt-mechanic. Use when the user asks for a new album or song idea, "something nobody has done", an unusual genre blend, where their music sits among other albums, or what is missing near a genre or artist.
---

# Music gap finder

The map places every album by what its Wikipedia description says, so similar records sit close together. A **hole** is a spot inside the busy part of the map where no album sits, yet the albums around it come from at least 6 artists and 3 genre families. The neighbours describe what the missing album would sound like.

The data ships with the skill: no GPU, no API key, standard-library Python.

## Steps

1. **Find candidate holes.**
   - From a genre, artist or title: `python scripts/gaps.py near "<text>"` gives the 3 nearest holes.
   - Browsing: `python scripts/gaps.py list [WORD]` shows every hole (29), or only those whose neighbours match WORD.
2. **Read one hole:** `python scripts/gaps.py show N` gives its 12 neighbours and the next 12 albums around it.
3. **Write the concept** in this shape, one per hole, 2–3 holes for the user to choose from:
   ```
   ### <Working title>
   Hole #N · nearest: <2-3 albums / artists>
   - Blended from: <the two neighbour sounds the album fuses>
   - Leans toward: <a third neighbour that colours it>
   - Must not copy: <the single closest album; the new one must not sound like it>
   - Idea: <2 sentences: the story or setting, and what you hear>
   - Sound line: <genre + era, mood, 3-4 instruments, tempo; no artist names>
   ```
   Build the idea from what the neighbours have in common and what none of them does. Skip neighbours that are there by accident (comedy records, compilations, an artist's greatest-hits) and say so.
4. **Hand over:** pass the sound line to **suno-prompt-mechanic** for the full Suno style prompt. Never put an artist or album name in a Suno style: the neighbours are research, not prompt words.

## What not to do

| Mistake | Instead |
|---|---|
| Treating the map as a sound measurement | It maps descriptions, not audio: a hole means no album has been *described* that way. Check the idea by ear after generating |
| Copying the nearest album | Name it under "Must not copy" and steer away from it |
| One concept only | Offer 2-3 holes so the user picks |
| Artist names in the Suno style | Describe the sound; suno-prompt-mechanic does this |
