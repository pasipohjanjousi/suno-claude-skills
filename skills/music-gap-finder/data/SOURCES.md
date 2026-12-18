# Data sources

- **albums.jsonl.gz:** one album per line, `[wikidata_id, title, artist, year, genres, x, y]`, 102,112 albums.
- **holes.json:** 29 holes, each with its position and its 12 nearest albums.

Album, artist, year and genre facts come from **Wikidata** (CC0, public domain).

The x, y positions are a 2-D layout (UMAP) of text embeddings (bge-large) of each album's English **Wikipedia** description. Only the two coordinates ship here: no Wikipedia text and no embeddings. Rebuild the map from Wikidata and Wikipedia yourself if you need either.

Holes are grid points inside the populated area whose nearest album is far away, with neighbours on at least 5 of 6 sides, from at least 6 artists and 3 genre families. Holes next to extremist music are left out, and the albums of every artist tagged with extremist genres are removed from the data.
