# Development batch 14

Completed Hebrew (388 supplemental keys; 132 upstream keys preserved), Arabic and Persian (520 each): 1,428 additional entries. Cumulative 25,835 entries across 62 supplemental locale files. Full key coverage for 63/145 target locales including original English; 40,493 target entries remain missing. Zero structural audit issues and no collisions with official keys. All three new files passed command, identifier, ordered format placeholder, and bidi override control checks. Eight unit tests passed. The first Arabic upload failed; the replacement upload was verified and validated.

All 84 candidate Minecraft/loader pairs audited; 51 pairs have full key coverage for the 62 translated/adapted locales. 1,614,888 reusable entries and 198,580 still missing across these locales and historical pairs. Counts include repetition across targets, not independent translations or verified runtime compatibility. Historical license holds unchanged.

Both Minecraft 26.3 development JARs rebuilt and statically validated. Fabric SHA-256: `488a0629af15d1ee8ac44ee60d238a2353f42ad7cd1a328568831acd5197b779`. NeoForge SHA-256: `f3d3e67cbd5f5cbbf745a80829d594ce6c900ac9483c61342fc13d7a86b7f787`. Runtime testing, including right-to-left rendering, and linguistic review remain pending. Armenian and Georgian remain pending. No release binaries published.
