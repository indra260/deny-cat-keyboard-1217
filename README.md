# Deny Everything — Sent to Boss

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty "Deny Everything: The Cat on the
Keyboard": one frame, one denial, already too late.

A huge orange cat sits on the keyboard wearing a crooked innocent
halo, one paw raised in a "who, me?" and the other still planted on
a glowing ENTER key. Behind it the monitor glows with gibberish
addressed TO:BOSS under a red SENT! stamp. The evidence text sits
in the zones the cat cannot cover, so the whole gag reads at
thumbnail size.

## Run

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (1024x1024, well under the 1 MiB gate).
Pure standard library: the scene is rasterised by hand at double
size, box-downsampled, and encoded with a hand-rolled PNG writer.
No network, no randomness, byte-identical on every run.
