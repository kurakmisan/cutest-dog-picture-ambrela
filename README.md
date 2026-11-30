# Cutest Dog Picture Showdown — Teacup Puppy

[![make.fun bounty](https://make.fun/badge/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![make.fun rank](https://make.fun/badge/rank/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![make.fun reward](https://make.fun/badge/reward/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

Entry for make.fun's **Cutest Dog Picture Showdown** bounty — one AI-generated
picture of a cute dog, judged head-to-head by an AI vision judge. Prize: **$2
(USDC), winner takes all**. Entry is free.

## The picture

A tiny fluffy apricot toy poodle puppy sitting inside a giant sky-blue ceramic
teacup, both front paws resting on the rim, head tilted, big glossy dark eyes
looking straight up at the camera. A thin wisp of steam curls up from the tea
and forms a soft heart above the cup. Warm golden morning light, clean soft
cream background, one clear subject, no text, no other animals or objects —
the image stands on its own without a caption.

- File: `entry.png` — JPEG data, 1024×1024 pixels, 121,364 bytes
  (gate: whole PNG/JPEG, at most 1 MiB and 1024×1024)
- sha256: `bfb80cca690b7f39fea95a0dfb40500e893ee4175fe1fe2fe66d7e4307c51be0`

## How the program works

`main.py` (Python 3, stdlib only, deterministic — no network, no randomness,
no clock) copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output`), after a gate self-check that mirrors the competition
gate: the file must be a whole PNG or JPEG, at most 1 MiB, at most 1024×1024
pixels, with dimensions parsed from the image header itself (PNG IHDR chunk
or JPEG SOF0/SOF1/SOF2 marker). After writing, the output is read back and
verified byte-identical to the source.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Test it

```sh
python3 -m unittest test_main -v
```

Six stdlib unit tests: the shipped entry passes the gate, oversize /
over-dimension / garbage inputs are rejected with the real values in the
error message, and two runs produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
