[![make.fun](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/kampungamanah/guard-dog-b28/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/kampungamanah/guard-dog-b28/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

# World's Worst Guard Dog: The Snack Heist

A wordless sight gag, drawn procedurally with the Python standard library
only — no image assets, no fonts, no lettering of any kind.

The scene: a big golden guard dog, red collar and gold star badge on full
display, sits in the kitchen beaming with dopey pride. Eyes squeezed shut,
tongue lolling, tail wagging hard enough to leave motion arcs, he holds out
a silver tray piled with cookies, chips and a sausage — serving it, waiter
style, to the tiny raccoon sitting on the counter. The raccoon, bandit mask
and all, has both cheeks stuffed round, one paw clutching a cookie and the
other already reaching back for more. A tipped cookie jar, a spilled chip
bag and a trail of crumbs across the floor tell the rest of the story, and
the little hearts floating between them say exactly how this guard dog
feels about his new partner in crime.

Craft notes: everything is painted from primitives (circles, ellipses,
polygons, arcs) onto a 2048×2048 supersampled canvas, then box-filtered
down to the required 1024×1024 PNG so edges stay smooth at thumbnail size.
The staging is deliberately simple — dog left, raccoon right, snacks in the
middle — so the joke reads in one glance: the guard is not just failing to
stop the heist, he is catering it.

Run `python3 main.py` and it writes `/output/entry.png` (1024×1024,
deterministic byte-for-byte across runs).
