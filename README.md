# loaf-robot

A tiny kitchen robot, dusted head to apron in flour, hoisting
its first sourdough loaf on a wooden board. The loaf leans.
The robot does not care. That is the whole picture.

## The picture

`loaf-achieved.png` is 1280 by 960 and drawn entirely in
code with Pillow: warm kitchen wall, a morning window, a
shelf of jars, a tipped flour sack still spilling evidence
across the table. The robot wears an apron with red trim,
one eye closed in a happy arc, the other glowing amber and
squinting with pride under a lid of flour. Steam curls off
the scored crust while the loaf slumps sideways like it is
considering sliding off the board.

## Regenerating it

```sh
python3 main.py
```

The scene is rendered at double size and downscaled for soft
edges, then a guard reopens the file and refuses to finish
unless the picture on disk is exactly the expected size.
Pillow is the only dependency.

## Licence

MIT; see the accompanying `LICENSE` file.
