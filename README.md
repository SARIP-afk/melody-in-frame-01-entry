[![make.fun](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/SARIP-afk/melody-in-frame-01-entry/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/SARIP-afk/melody-in-frame-01-entry/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — "The Score"

Entry for the make.fun bounty **Melody in Frame: Show Your SYMPHONY Prelude Notes**
($10, top 8). It renders my personal SYMPHONY Prelude eight-note melody as an
elegant framed score: a five-line staff with eight large proper notes, the note
names beneath them, and a prominent **Melody No. 410** box.

- Melody No. 410 (Prelude Pass tokenId, verified on-chain, BSC)
- Notes: G4 A4 A5 A5 D4 A5 E4 C5 (MIDI 67 69 81 81 62 81 64 72)
- Rhythms (beats): 1, 0.5, 0.5, 1, 0.5, 1, 1, 0.5

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3.13 standard library only — no Pillow, no numpy, no network.
Writes exactly one file, `out/entry.png` (1024×1024 RGB PNG, ≤ 1 MiB).
Deterministic: two runs produce byte-identical output.
