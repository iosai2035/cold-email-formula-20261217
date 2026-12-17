#!/usr/bin/env python3
"""
The Cold-Email Subject Line Formula -- make.fun entry.

One reusable fill-in formula + one filled example, under 40 words total,
that gets a busy stranger to open a cold email.

Method (research first, then build):
  * Belkins analysed 5.5M cold emails: personalised subject lines opened at
    46% vs 35% without personalisation, replies 3% -> 7%; short lines
    (2-4 words) opened best (46%), 10-word lines worst (34%).
  * Hunter's 31M-email data puts the reply sweet spot around 5-6 words,
    and adding a SECOND custom attribute lifted opens 35.4% -> 40.2%.
  * Winning patterns across both: a specific observation / trigger event /
    specific question, colleague-like plain tone, important words first
    (mobile truncates around 35-50 chars), a number only when real and
    specific, and no spam words, fake Re:/Fwd:, ALL CAPS or urgency theatre.

So the strongest lane is: recipient name (first personal attribute) +
a quantified, concrete leak at their company (second custom attribute,
forces specificity) + a low-threat question a colleague might ask.
The pool below includes weaker generic / spammy lanes as foils; each pair
is scored on the judging criteria (practicality, specificity, reusability,
craft) and the winner is printed. Deterministic, stdlib only, no network.

Gate: printed entry text is UTF-8, 1-280 characters, under 40 words total.
"""

import argparse
import os
import re
import sys

# --------------------------------------------------------------------------
# Candidate pool: (lane, formula, example). All lines are original.
# A formula's slots are bracketed placeholders; its fixed words must appear
# in the example, in order, for the example to "follow the formula".
# --------------------------------------------------------------------------
CANDIDATES = [
    (
        "name + quantified leak + low-threat question",
        "[Name], [number] [leak] at [Company] — worth fixing?",
        "Maya, 31% mobile checkout drop at Brightcart — worth fixing?",
    ),
    (
        "name + observed trigger + quick question",
        "[Name], saw [trigger] at [Company] — quick question?",
        "Maya, saw the Berlin warehouse opening at Brightcart — quick question?",
    ),
    (
        "specific question about a concrete metric",
        "Why is [Company]'s [metric] at [number], [Name]?",
        "Why is Brightcart's refund rate at 14%, Maya?",
    ),
    (
        "mutual-context opener (needs a real shared contact)",
        "[Name], [Mutual] suggested I ask about [topic]",
        "Maya, Daniel suggested I ask about checkout speed",
    ),
    (
        "generic praise (foil: vague, no specifics)",
        "[Name], love what [Company] is doing — let's chat?",
        "Maya, love what Brightcart is doing — let's chat?",
    ),
    (
        "spammy urgency (foil: trigger words, fake pressure)",
        "FREE [offer] for [Company] — act now, [Name]!!",
        "FREE audit for Brightcart — act now, Maya!!",
    ),
    (
        "fake reply thread (foil: deceptive gimmick)",
        "Re: [topic] at [Company]",
        "Re: checkout at Brightcart",
    ),
    (
        "vague benefit claim (foil: unquantified promise)",
        "[Name], grow [Company] faster with [tool]",
        "Maya, grow Brightcart faster with Checkoutly",
    ),
]

SPAM_WORDS = {
    "free", "guaranteed", "guarantee", "act", "now", "urgent", "limited",
    "offer", "deal", "discount", "winner", "cash", "risk-free", "!!!",
    "exclusive", "amazing", "incredible", "revolutionary",
}
VAGUE_WORDS = {
    "love", "great", "awesome", "amazing", "faster", "better", "grow",
    "synergy", "leverage", "disrupt", "game-changer", "world-class",
    "leading", "innovative", "solutions",
}
SLOT_RE = re.compile(r"\[[^\]]+\]")
WORD_RE = re.compile(r"[A-Za-z0-9%']+")


def entry_text(formula, example):
    return "Formula: %s\nExample: %s" % (formula, example)


def words(text):
    """Real words only: a standalone dash is punctuation, not a word."""
    return [w for w in text.split() if WORD_RE.search(w)]


def word_count(text):
    return len(words(text))


def _normalise(token):
    return token.strip(",.!?—-").lower()


def fixed_words(formula):
    """Words in the formula outside the bracketed slots, in order.

    A possessive fragment left by a slot (``[Company]'s`` -> ``'s``) is not
    a fixed word -- it rides on whatever fills the slot -- so it is dropped.
    """
    return [_normalise(w) for w in SLOT_RE.sub(" ", formula).split()
            if _normalise(w) and not _normalise(w).startswith("'")]


def follows_formula(formula, example):
    """Every fixed word of the formula appears in the example, in order."""
    example_words = [_normalise(w) for w in words(example)]
    pos = 0
    for word in fixed_words(formula):
        found = False
        while pos < len(example_words):
            if example_words[pos] == word:
                found = True
                pos += 1
                break
            pos += 1
        if not found:
            return False
    return True


def score(formula, example):
    """Score one pair on practicality, specificity, reusability, craft.

    Returns (total, breakdown dict). Higher is better; hard gate failures
    (word/char limits, example not following formula) are heavily penalised
    so a non-compliant pair can never win.
    """
    text = entry_text(formula, example)
    slots = SLOT_RE.findall(formula)
    ex_words = words(example)
    lowered = {_normalise(w) for w in words(formula + " " + example)}

    # --- Practicality: would a busy stranger open it? ---------------------
    practicality = 0.0
    # Personalised with the recipient's name (Belkins: 46% vs 35% opens).
    if any("name" in s.lower() for s in slots):
        practicality += 3.0
    # Important words first: mobile truncates around 35-50 chars, so the
    # name must lead the line and the quantified detail must land inside
    # that window -- a name tacked on the end is invisible in the inbox.
    if formula.startswith("[Name]"):
        practicality += 1.5
    digit_at = next((i for i, ch in enumerate(example) if ch.isdigit()), None)
    if digit_at is not None and digit_at < 35:
        practicality += 1.0
    # A question invites a reply and reads like a colleague, not a pitch.
    if example.rstrip().endswith("?"):
        practicality += 2.0
    # Short enough to survive mobile truncation and a glance.
    if len(example) <= 60:
        practicality += 2.0
    if 5 <= len(ex_words) <= 9:
        practicality += 2.0
    # Spam triggers and shouting kill opens (and deliverability); vague
    # praise reads as a blast, so a busy stranger deletes it unread too.
    practicality -= 2.5 * len(lowered & SPAM_WORDS)
    practicality -= 1.0 * len(lowered & VAGUE_WORDS)
    if "!!" in example or example != example.lower() and example.isupper():
        practicality -= 3.0
    if example.lower().startswith(("re:", "fwd:")):
        practicality -= 4.0  # deceptive fake-thread gimmick

    # --- Specificity: concrete details, not vague praise -----------------
    specificity = 0.0
    if re.search(r"\d", example):
        specificity += 3.0  # a real, quantified detail
    if any("company" in s.lower() for s in slots):
        specificity += 1.5  # forces a recipient-specific fact
    # A second custom attribute beyond the name (Hunter: +~5pts opens).
    if len(slots) >= 3:
        specificity += 1.5
    specificity -= 1.5 * len(lowered & VAGUE_WORDS)

    # --- Reusability: few, obvious slots ----------------------------------
    reusability = 0.0
    if 3 <= len(slots) <= 4:
        reusability += 3.0
    elif len(slots) == 2:
        reusability += 1.0
    else:
        reusability -= abs(len(slots) - 4) * 1.5
    # Slots named for what to fill in, not [x] / [thing].
    if all(len(s) > 4 for s in slots):
        reusability += 1.0

    # --- Craft: compact, natural, example follows formula exactly --------
    craft = 0.0
    if follows_formula(formula, example):
        craft += 3.0
    else:
        craft -= 10.0  # criterion 5, and a hard quality gate
    if word_count(text) < 40:
        craft += 1.0
    else:
        craft -= 10.0
    if len(text) <= 280:
        craft += 1.0
    else:
        craft -= 10.0
    if len(ex_words) > 9:
        craft -= (len(ex_words) - 9) * 0.5
    if len(example) > 60:
        craft -= (len(example) - 60) / 20.0

    breakdown = {
        "practicality": round(practicality, 2),
        "specificity": round(specificity, 2),
        "reusability": round(reusability, 2),
        "craft": round(craft, 2),
    }
    return round(sum(breakdown.values()), 2), breakdown


def ranked():
    rows = []
    for lane, formula, example in CANDIDATES:
        total, breakdown = score(formula, example)
        rows.append((total, lane, formula, example, breakdown))
    # Deterministic: score desc, then shorter entry, then lane name.
    rows.sort(key=lambda r: (-r[0], len(entry_text(r[2], r[3])), r[1]))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Print the winning cold-email subject-line formula + example.")
    parser.add_argument("--explain", action="store_true",
                        help="show scores, counts and the runner-up margin")
    parser.add_argument("--candidates", action="store_true",
                        help="list every candidate pair with its score")
    args = parser.parse_args(argv)

    rows = ranked()
    best_total, best_lane, formula, example, breakdown = rows[0]
    text = entry_text(formula, example)

    # Self-checks for the gate and the brief.
    assert 1 <= len(text) <= 280, "entry must be 1-280 characters"
    assert word_count(text) < 40, "formula + example must be under 40 words"
    assert follows_formula(formula, example), "example must follow the formula"
    text.encode("utf-8")  # must be valid UTF-8

    if args.candidates:
        for total, lane, f, e, bd in rows:
            print("%6.2f  %s" % (total, lane))
            print("        Formula: %s" % f)
            print("        Example: %s" % e)
            print("        %s" % bd)
        return 0

    if args.explain:
        runner = rows[1]
        print(text)
        print()
        print("Lane: %s" % best_lane)
        print("Words: %d (limit: under 40)" % word_count(text))
        print("Characters: %d (limit: 280)" % len(text))
        print("Example subject: %d chars, %d words" % (len(example), word_count(example)))
        print("Slots: %s" % ", ".join(SLOT_RE.findall(formula)))
        print("Score: %.2f %s" % (best_total, breakdown))
        print("Runner-up: %s (%.2f) -- margin %.2f"
              % (runner[1], runner[0], best_total - runner[0]))
        return 0

    # Default: exactly the entry text, nothing else.
    print(text)
    try:
        if os.path.isdir("/output"):
            with open("/output/entry.txt", "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
    except OSError:
        pass  # local runs must never fail over the optional output file
    return 0


if __name__ == "__main__":
    sys.exit(main())
