# Development batch 17

Added Tagalog, Tamil, Kannada, Mongolian and Lao (520 keys each): 2,600 additional locale entries. Tagalog is adapted from Filipino, with 269 of 520 values changed, rather than 520 independently translated strings. The other four files were authored in full. Cumulative 33,635 entries across 77 supplemental locale files. Full key coverage for 78/145 target locales including original English; 32,693 target entries remain missing. Zero structural audit issues and no collisions with official keys. All five new files passed command, identifier and ordered format placeholder checks. Eight unit tests passed.

All 84 candidate Minecraft/loader pairs audited; 51 pairs have full key coverage for the 77 translated/adapted locales. 2,111,763 reusable entries and 252,730 still missing across these locales and historical pairs. Counts include repetition across targets, not independent translations or verified runtime compatibility. Historical license holds unchanged.

Both Minecraft 26.3 development JARs rebuilt and statically validated. Fabric SHA-256: `b7361bf451b70061368c6546749c171d95e00ccc8768b2b2394065c3f40c4b24`. NeoForge SHA-256: `942b5bc3c92d4403e34e2766f1df0c5e4376417ea2313fc878fd4a419e442139`. Runtime testing and native-speaker linguistic review remain pending. No release binaries published.
