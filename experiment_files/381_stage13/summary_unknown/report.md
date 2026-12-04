# "Unknown"-type writes at the initial position (EXPLORATORY; a40 residuals; rules sha caa0c3ae…)

UNK token set: 34 tokens (e.g. ' None', 'unk', 'na', 'None', ' na', 'none', ' none', 'NA', ' unknown', ' Na', 'Unknown', 'unknown', 'Na', ' NA', ' Unknown', ' anonymous', 'anonymous', ' Anonymous', 'UNK', 'Anonymous', '无', ' NONE', 'NONE', 'UNKNOWN', ' unspecified'); REF set 80.
Baselines: share_UNK of random directions 0.0006, vocabulary share 0.0002.

## Key contrasts

- A share_UNK P0 − random (target): +0.0121 [+0.0085, +0.0157]
- A share_UNK P0 − PS (target): +0.0124 [+0.0089, +0.0161]
- A push_UNK P0 (target): +0.5609 [+0.5248, +0.5998]
- A push_UNK P0 − PS (target): +0.4757 [+0.4282, +0.5255]
- A push_UNK P0 true − false_0 (target): -0.0761 [-0.1296, -0.0253]
- A push_UNK P0 true − deleted (target): -0.0589 [-0.1048, -0.0115]
- B push_UNK P0 (target): +0.7243 [+0.6787, +0.7716]
- L62 prob_UNK P0 (target): +0.0036 [+0.0029, +0.0044]
- L62 prob_UNK PS (target): +0.0003 [+0.0002, +0.0003]
- A push_UNK P0 target − control (within bins): -0.0465 [-0.0952, +0.0037]
- A push_UNK P0 (control): +0.6710 [+0.6430, +0.6974]
- A share_UNK P0 − random (control): +0.0287 [+0.0237, +0.0340]

**Reading (rule): (a) holds: P0 writes toward "unknown" in band A. (b) recognised papers write "unknown" just as much (bounded within ±50 % of the target value).**

## Per unit (target, true title): share_UNK / push_UNK at P0 and PS

| unit | P0 share | PS share | P0 push | PS push |
|---|---|---|---|---|
| 50 | 0.0013 | 0.0004 | +0.006 | -0.018 |
| 51 | 0.0000 | 0.0000 | -0.042 | -0.086 |
| 52 | 0.0290 | 0.0002 | +0.114 | -0.000 |
| 53 | 0.0145 | 0.0005 | +0.101 | +0.053 |
| 54 | 0.0305 | 0.0000 | +0.215 | -0.013 |
| 55 | 0.0051 | 0.0002 | +0.108 | +0.012 |
| 56 | 0.0004 | 0.0001 | +0.023 | +0.034 |
| 57 | 0.0034 | 0.0007 | +0.069 | +0.047 |
| 58 | 0.0009 | 0.0001 | +0.088 | +0.063 |
| 59 | 0.0006 | 0.0007 | +0.026 | +0.043 |
| 60 | 0.0007 | 0.0001 | +0.109 | -0.025 |
| 61 | 0.0015 | 0.0003 | +0.433 | +0.063 |
| 62 | 0.0001 | 0.0005 | +1.495 | +0.655 |
| A | 0.0127 | 0.0003 | +0.561 | +0.085 |
| B | 0.0025 | 0.0006 | +0.724 | +0.191 |
| L62 | 0.0001 | 0.0005 | +1.495 | +0.655 |

Limits: attention + MLP combined (residual differences); L63 not stored; token sets are text heuristics; teacher forcing, one prompt.