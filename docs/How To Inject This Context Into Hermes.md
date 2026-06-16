# How To Inject This Context Into Hermes

Use this repo as a read-only or copied context vault.

## Recommended pattern

1. Clone the engine repo and this context pack.
2. Open `vault/` in Obsidian.
3. Point Hermes at `vault/Dashboard.md` first.
4. Ask it to use the engine repo's `clippings-skill-harvester`, `market-research-calibration`, `canon-promotion-gate`, and `loop-scoreboard` skills.
5. Do not load the whole vault into prompt context. Search/read the relevant index first, then drill down.

## First prompt

```text
Use the Agent Intelligence Economy engine against this context pack. Read vault/Dashboard.md and the relevant index notes. Produce a short map of what context exists, then recommend the first three high-leverage promotion/hardening passes.
```
