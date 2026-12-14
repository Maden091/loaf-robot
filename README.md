[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Maden091/loaf-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Maden091/loaf-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

# loaf-robot

One small kitchen robot. One first sourdough, held overhead
on a wooden board like a trophy. Flour on the apron, flour
on the chin, flour on the floorboards. The loaf leans hard
to one side, clearly considering an escape, and the baker
could not be prouder. That is the entire joke, and it lands
in a single glance.

## What you are looking at

`loaf-achieved.png`, 1280 by 960, painted start to finish
in code with Pillow. Behind the hero: a warm cream wall, a
morning window with the sun already up, a shelf of three
quiet jars, a pan hanging in the corner, and a flour sack
tipped over on the table still spilling its evidence.

The robot wears a cream apron with red trim and one honest
pocket. Its face is a dark screen holding two expressions
at once: the left eye closed in a happy arc, the right eye
a glowing amber disc narrowed into a proud squint under a
lid of flour. Steam curls off three pale scores slashed
across the crust while the loaf slumps sideways on its
board.

## Making it again

```sh
python3 main.py
```

The scene is drawn on a canvas twice the final size and
shrunk back down, which keeps every edge soft without any
hand-tuned antialiasing. A final guard reopens the saved
file and refuses to finish unless the picture on disk is
exactly 1280 by 960. Pillow is the only dependency; there
are no image assets, fonts, or downloads involved.

## Layout of the code

`main.py` keeps the whole palette in one dictionary, then
paints in story order: room, baker, loaf, table, and the
flour mess last so it dusts over everything it should.
Each layer is a small function taking the same pen, which
makes nudging a single element a one-line change.

## Licence

MIT. The full text sits in the accompanying `LICENSE` file.
