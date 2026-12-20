# Deny Everything — One Paw Up, One Paw Guilty

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A one-frame picture entry for the make.fun bounty
[Deny Everything: The Cat on the Keyboard](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7).

A giant orange cat is caught on the keyboard mid-crime. One paw is
raised in an oath of innocence — crooked halo, lawyer tie, toe beans
to the camera, worried brows — while the other paw stays planted on
glowing keycaps and its striped tail presses a giant red ENTER. The
screen behind it already shows the verdict: `TO: ALL (47)`, a row of
gibberish, and a tilted red `SENT!` stamp. The denial arrives exactly
one keypress too late.

## How it runs

`main.py` is a dependency-free Python program (standard library only).
It rasterizes the scene at 2x supersample with its own shape and
bitmap-font renderer, box-downsamples to 1024x1024, and writes a
deterministic PNG with its own encoder to `/output/entry.png`
(or to a path given as the first argument).

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes out.png
```

The output is byte-identical on every run: 1024x1024 PNG, well under
the 1 MiB gate, and every story element (halo, raised paw, planted
paw, tail on ENTER, `TO: ALL (47)`, gibberish, `SENT!`) stays legible
at 256px thumbnail size.
