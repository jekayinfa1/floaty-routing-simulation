# Model choice and the risk of retries

Femi Jekayinfa · Floaty · Technical paper 02

What happens to a queued request if the account behind a model name changes?
This reference simulation tests two decisions separately. Which destination did
the user authorize? If the reply is lost, may the router submit the work again?

## Reproduce the table

Run `python3 routing.py` with Python 3.9 or later and assertions enabled.
It uses the standard library, prints counts, checks the expected totals and
writes or replaces `routing-results.csv` beside the script. No keys, network
connections or Floaty installation are needed.

| Selection rule | Correct first decision /12 | Conforming with one send at most /36 | Conforming with retry /36 | Extra sends under retry |
| --- | ---: | ---: | ---: | ---: |
| First match | 5 | 15 | 12 | 10 |
| Identifier only | 9 | 27 | 21 | 9 |
| Identifier and approved revision, reject duplicates | 12 | 36 | 30 | 6 |

Two modes × six catalogs × three responses × three selectors × two retry
rules give 216 synthetic traces. In the CSV, `-` means no dispatch. A trace
conforms when both `first_mismatch` and `replay` are zero. The manual oracle
requires a stop for any duplicate identifier, even when an alternative exists.
The ranking depends on this policy. An extra send does not establish a second
downstream effect. These counts cannot estimate production failure rates.

ChatGPT assisted with simulation design, code and analysis.
