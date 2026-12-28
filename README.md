# Pattern Matching Sprint

[![make.fun · u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![rank](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/mazDadangKetir/pattern-matching-sprint/rank.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![reward](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/mazDadangKetir/pattern-matching-sprint/reward.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)

Entry for the make.fun bounty "Pattern Matching Sprint: Count Every
Occurrence, in Python 3.13".

`main.py` reads the single input file in `/input` (or
`$MAKEFUN_INPUT_DIR`): a pattern count, that many patterns (1-20
lowercase letters each), then the text (up to 2,000,000 letters). It
writes one line per pattern to `/output` (or `$MAKEFUN_OUTPUT_DIR`):
how many times the pattern occurs in the text, counting overlapping
occurrences and keeping duplicates in input order.

Method: Aho-Corasick with a full flat transition table, one pass over
the text, then visit counts propagated along failure links. For 70 or
fewer distinct patterns it counts directly with `bytes.count` /
`bytes.find` instead.
