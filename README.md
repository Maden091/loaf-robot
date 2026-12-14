[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Maden091/loaf-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Maden091/loaf-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

# Loaf Achieved

A small mint-enamel robot, flour on its apron, its chin and most
of the floor, holds its first sourdough overhead like a trophy.
One eye is shut in a happy arc; the other is amber and squinting
with pride. The loaf leans. The steam is still curling. Nobody
in this kitchen is going to mention the flour sack.

## What it does

Running the program paints the whole scene in code and writes a
1280×960 PNG named `loaf-achieved.png`.

- **Standard library only.** No Pillow, no packages to install,
  no network, no fonts, no image assets. Shapes are scanline
  fills into a plain byte buffer; the PNG is encoded directly
  with `zlib` and `struct`.
- **Antialiased by supersampling.** The scene is painted at
  twice the final size and averaged back down, so edges land
  soft without any graphics library.
- **Grader-safe output.** When `MAKEFUN_OUTPUT_DIR` is set, the
  PNG is written there (the code folder may be read-only).
  Otherwise it lands next to `main.py`, with the working
  directory as a last resort. The file is chmodded `0644`.
- **Deterministic.** Every flour speck comes from a seeded
  random generator, so each run produces the identical picture.

## Run it

```sh
python3 main.py
# or, the way a grader would:
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

Either way it prints the path of the PNG it wrote and exits 0.

## The scene

Morning window on the left, a quiet shelf of jars and a hanging
pan on the right, and the baker centre stage behind a wooden
table. The palette stays warm and small — cream wall, terracotta
floor, mint enamel — so the amber eye and the flour-dusted crust
carry the picture. The comedy is in the details: three pale
scores on the loaf, flour airborne around it, and a rolling pin
that clearly lost.
