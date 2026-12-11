# Initial development audit — 2026-12-11

## Verified target

- Minecraft 26.3, Fabric, upstream REI 26.3.824.
- 520 English reference keys in the SHA-512 verified upstream JAR; 32 upstream locale files.
- 145 Minecraft locale codes from the existing 26.3 language inventory; language menu validation still pending.
- 66,328 missing target-locale entries before our additions; 65,869 after this development batch.
- French (France): 234 official keys + 286 supplemental keys = 520.
- Spanish (Spain): 347 official keys + 173 supplemental keys = 520.
- 459 supplemental strings, AI-assisted; automated key, placeholder and formatting-token checks pass, no upstream key replaced. Linguistic review remains pending.

## Compatibility inventory

The public upstream release index provided 616 release records, from which 84 Minecraft/loader candidate pairs were selected: 52 Fabric, 13 Forge, 19 NeoForge. This is not a complete CurseForge inventory or proof of compatibility.

53 unique upstream candidate archives were downloaded locally and SHA-512 verified. 52 declare MIT and contain its notice (79 candidate pairs). One archive (REI 3.3.0+fabric, shared by five Minecraft 1.14–1.14.4 candidates) declares MIT but lacks a root license notice; confirm historical source and attribution before distribution. Archive-level evidence does not establish rights for every third-party contribution.

Additional historical CurseForge-only candidates require separate review, including Rift/Forge 1.13.x and 1.18.x entries. No Rift support is promised.

See [compatibility-candidates.csv](compatibility-candidates.csv).

## Local build

- Eight audit unit tests passed.
- The development-only Fabric test JAR includes French and Spanish overlays, exact Minecraft and REI dependencies, MIT notice and provenance metadata.
- Two independent builds produced SHA-256 `589089261b4eae65d43a1e468a5687b173a29a60d3188affa7c18b44106bf444`.
- Static archive and overlay validation: PASS.
- Actual loader startup, resource merging, graphics/gameplay, NeoForge and Forge packaging: NOT TESTED.
- No release or distribution binaries have been published.

Local reports and original upstream archives remain on the development machine, not in this public repository.
