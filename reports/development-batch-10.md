# Development batch 10

Added Greek, Slovenian, Serbian Latin, Serbian Cyrillic, Lithuanian and Latvian (520 keys each): 3,120 additional locale entries, including 520 Cyrillic script adaptations of the Serbian Latin text. Cumulative 17,127 entries across 45 supplemental locale files. All 520 reference keys covered in each new locale; 46/145 target locales have full key coverage including original English, and 49,201 target entries remain missing. Zero structural audit issues and no collisions with official keys. Eight unit tests passed.

The Cyrillic adaptation initially transliterated the word `give` within `/recipe give @p *`; this was corrected before the build. An additional command and identifier preservation check passed for all six new locales after narrowing an overly broad slash-matching expression that had falsely flagged a Lithuanian UI label. Native-speaker review remains pending.

All 84 candidate Minecraft/loader pairs audited; 51 pairs have full key coverage for the 45 translated/adapted locales. 1,062,251 reusable entries and 137,208 still missing across these locales and historical pairs. Counts include repetition across targets, not independent translations or verified runtime compatibility. Historical license holds unchanged.

Both Minecraft 26.3 development JARs rebuilt and statically validated. Fabric SHA-256: `b999493a2615fc7e2fe9a071352df8d847d8052301874744db33f76884ccbb61`. NeoForge SHA-256: `cd86cd1f92d27dff386d99ac828fbec196933f3983684ee25aac3ba20d234ce9`. Runtime testing and linguistic review remain pending. No release binaries published.
