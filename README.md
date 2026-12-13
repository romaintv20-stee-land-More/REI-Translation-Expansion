# REI Translation Expansion

Independent, work-in-progress localization add-on for [Roughly Enough Items (REI)](https://github.com/shedaniel/RoughlyEnoughItems) by shedaniel and its contributors.

## Scope

- Supplement missing REI interface translations in Minecraft's supported languages without replacing existing upstream translations.
- Start with Minecraft 26.3 / REI 26.3.824 (Fabric), then validate each exact Minecraft, REI and loader combination.
- The original REI mod remains a separate required dependency; no upstream mod JAR or Minecraft game assets are bundled.
- Translations are AI-assisted (ChatGPT) and require linguistic and in-game review. An English fallback is not counted as a completed translation.

## Status

Development only. 102 supplemental locale files are structurally complete for REI 26.3.824, with 44,883 entries including regional and script adaptations. Fabric and NeoForge development JARs have passed static checks; in-game testing and linguistic review remain pending. No release binaries have been published.

See [development batch 22](reports/development-batch-22.md), the [initial development audit](reports/initial-development-audit.md) and [compatibility candidate matrix](reports/compatibility-candidates.csv). The initial compatibility inventory is based on publicly listed upstream versions; historical licenses, actual artifact metadata, dependency ranges and in-game behavior must be checked before release.

## Development

Use Python 3.10+ and the audit tool in `tools/audit.py` against a locally downloaded, verified upstream JAR. Keep translations separate from the upstream reference files. Only keys absent from the upstream locale may be packaged.

## License and credits

MIT, with the original REI copyright notice retained. REI is developed by shedaniel and contributors. See LICENSE. This project is not affiliated with or endorsed by REI or Mojang. No upstream dependency binaries are redistributed.

Planned distribution: CurseForge and Nexus Mods, with source code on GitHub.
