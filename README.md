# The Cold-Email Subject Line Formula

[![make.fun](https://make.fun/badge/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68)
[![rank](https://make.fun/badge/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68/iosai2035/cold-email-formula-20261217/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68)
[![reward](https://make.fun/badge/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68/iosai2035/cold-email-formula-20261217/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-the-cold-email-subject-line-formula-0cb3ce68)

One reusable fill-in subject-line formula plus one filled example, under
40 words in total, built to get a busy stranger to open a cold email.

## The entry

> Formula: [Name], [number] [leak] at [Company] — worth fixing?
> Example: Maya, 31% mobile checkout drop at Brightcart — worth fixing?

18 words and 131 characters in total (labels included; the standalone
dash is punctuation, not a word) — inside the under-40-words brief and
the 280-character output gate. The example subject itself is 9 words /
60 characters, clear at a glance, and follows the formula
exactly: name, quantified leak, company, then the same closing question.

## How to run

```sh
python3 main.py              # prints exactly the two entry lines
python3 main.py --explain    # scores, word/char counts, runner-up margin
python3 main.py --candidates # every candidate pair the scorer considered
```

Standard library only, no network, deterministic. If an `/output`
directory exists, the default run also writes the entry to
`/output/entry.txt`.

## Why this formula

The program scores a small pool of original candidate pairs — including
generic-praise, spammy-urgency and fake-`Re:` foils — on practicality,
specificity, reusability and craft, penalising spam-trigger words, vague
praise, too many or too few slots, over-long subjects, and any example
that does not follow its formula's fixed words in order. This pair wins
because each slot forces a concrete, recipient-specific detail:

- **[Name] first** — personalisation is the single biggest lever in the
  data: Belkins' analysis of 5.5M cold emails found personalised subject
  lines opened at 46% vs 35% without, with replies rising 3% → 7%.
  Putting the name first also survives mobile truncation (~35–50 chars).
- **[number] [leak]** — a quantified problem at *their* company is a
  second custom attribute, not just a name token. Hunter's 31M-email
  data found a second custom attribute lifted opens from 35.4% to
  40.2%. The slot cannot be filled with vague praise; you must have
  done real homework, which is exactly what a busy stranger rewards.
- **at [Company]** — anchors the leak to their world, so the line reads
  as written for one person, not blasted to a list.
- **— worth fixing?** — a low-threat, colleague-like question. No spam
  words, no fake urgency, no ALL CAPS, no deceptive `Re:` — nothing for
  a spam filter or a sceptical reader to reject. Hunter puts the reply
  sweet spot around 5–6 words and Belkins found short lines open best;
  at 9 words with the specifics up front, this stays glanceable.

Four obvious slots, so it reuses for any recipient, company and offer:
swap in their name, a real measured leak, and their company, and the
question still works. (Figures above are published research findings,
cited as evidence for the design — not guarantees for any one email.)

Verified locally: `python3 main.py --explain` scores this pair 26.50
(practicality 11.5, specificity 6.0, reusability 4.0, craft 5.0), a
2.50 margin over the runner-up lane, and the built-in asserts confirm
18 words (< 40), 131 characters (≤ 280) and that the example follows
the formula's fixed words in order.

## License

MIT — see [LICENSE](LICENSE).
