# Clarification C1 (written 2026-12-03, before any data; does not change the readings)
Edge case not covered by the rules file: a candidate whose name contains no letter (e.g. the forced token is itself ',' or the
16 tokens contain no letter before a stop) is not a name: it can never HIT and is ranked last (score -inf) so that an empty sum
(0) cannot outrank real names. Such candidates are counted and reported.
