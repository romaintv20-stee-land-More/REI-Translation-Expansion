# Development batch 06

Added nine regional locale files (520 keys each): Canadian French, Swiss French, Argentine Spanish, Chilean Spanish, Ecuadorian Spanish, Mexican Spanish, Uruguayan Spanish, Venezuelan Spanish, and Austrian Standard German. These are adaptations of the combined upstream and supplemental French, Spanish and German source texts, not 4,680 independently authored translations. Regional wording shares a common base and requires native-speaker review. Five source-format discrepancies (two French, two Spanish, one German) were corrected in the new variants; existing upstream locale files remain untouched. Regional change counts versus the complete source: fr_ca 49, fr_ch 43, es_ar 75, es_cl 71, es_ec 71, es_mx 70, es_uy 76, es_ve 70, de_at 47.

4,680 additional locale entries; 8,596 cumulative across 28 supplemental locale files. All 520 reference keys covered in each of these locales. 29/145 target locales complete including original English; 57,732 target entries remain missing. Zero structural audit issues and no collisions with official keys. Eight unit tests passed.

All 84 candidate Minecraft/loader pairs audited; 51 pairs have complete key coverage for the 28 translated/adapted locales. 525,336 reusable entries and 81,474 missing entries for these locales across the historical matrix. Counts include repetition across targets, not independent translations or verified runtime compatibility. Historical license holds unchanged.

Both Minecraft 26.3 development JARs rebuilt and statically validated. Fabric SHA-256: `19c378a34a09eb6a3bf8bf370df4fc3e017b431138804f19117d3ad6a56238cf`. NeoForge SHA-256: `f0bc77dac8226641e7b8f37dfd4d51fb89c81e4c04f7c5fdb71c76842bf9ef45`. Runtime testing and linguistic review remain pending. No release binaries published.
