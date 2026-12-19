# Deny Everything — Both Paws Up, Tail on ENTER

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/rank.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![Reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/indra260/deny-cat-keyboard-1217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

One-frame picture entry for the make.fun bounty
"Deny Everything: The Cat on the Keyboard".

Both front paws are raised in surrender under a crooked halo —
the paws are clean. The tail, however, is planted on a giant
glowing ENTER key, and the screen behind already reads
TO: ALL (47), gibberish, SENT!

`main.py` is a pure-stdlib deterministic renderer: it rasterizes
the scene at 2x, box-downsamples to 1024x1024, and writes
`/output/entry.png` with its own PNG encoder. No dependencies,
byte-identical output on every run.

Run it the way the grader does:

```sh
python3 -P -s main.py
```
