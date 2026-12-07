# X1 findings (EXPLORATORY; written after the data; the rule readings are in report.md)

Rule readings:
- Primary SF (surname-first list): R3, partial.
- Replication CIT (citation format): R2, position gate (CI inside ±0.5).

What the numbers say. Values are W = Σ L56–63 MLP push, fixed scale; n = 600; 95 % CI in brackets.
- A surname in the FIRST answer slot gets only a small push:
  - SF +0.50 [0.27, 0.73]
  - CIT +0.27 [0.05, 0.49]
- The same surname in the chain prompt, where it is not first, gets +1.51 [1.18, 1.83].
- Paired differences on the same papers:
  - SF(first) − chain(surname) = −1.01 [−1.30, −0.71]
  - SF(first) − chain(initial) = +0.39 [0.23, 0.54]
  - So the first-slot surname sits much closer to the silent initial position than to the surname position.
- Reading: the silence is mainly a property of the first answer position. There is a small token-type part: a surname in the first slot gets about +0.3 to +0.4 more than an initial there.
- Recognised papers show a little more in the first slot (SF: target +0.79 vs control +0.22). Target − control is +0.38 [−0.09, +0.88], not significant.
- New puzzle. In SF, the position after "Surname," (G, which predicts the given name or initial) has a NEGATIVE title-specific push:
  - −1.05 [−1.39, −0.74] overall;
  - initial-first names −1.66; given-first names +0.45;
  - target −1.78 vs control −0.32.
  - Behaviourally, a39 P3 found the initial easier to guess once the surname is given. The two measures differ: W counts direct MLP effects only, P3 is the output. This needs checking before any interpretation.

Checks: DLA max ratio 0.126 (no WARN); tokenisation matched 600/600 in both formats; 0 skipped.
Limits: teacher forcing; the formats differ from the chain prompt in more than token order (prompt suffix, comma); direct effects only.
