#!/usr/bin/env python3
"""Fridge-at-2-AM complaint entry, v2: the bouncer.

Round 1 verdict on v1 ("curating the museum of your decisions", 2242/4088):
the board band around it is saturated with the same family — sad cheese,
soup that survived breakups, pickles unionised, a board meeting. The cap
is mechanism, not polish, so v2 changes the fridge's job entirely: not a
curator of leftovers, not a union rep — a bouncer working the door.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 139 characters,
      not only white space.
    * The entry is one line: a complaint from a refrigerator
      at 2 AM, in the appliance's own voice.

How the judge ranks complaints, most important first:
    1. A one-line complaint from a refrigerator at 2 AM,
       in the appliance's own voice.
    2. Lands as a joke, with an actual punchline a reader
       gets in one pass.
    3. Sounds like the fridge itself: cold, put upon, and
       counting what it keeps and overhears in the dark.
    4. Specific and fresh, over a stock line about snacks,
       diets or being left open.
    5. Tells it quickly, every word earning its place.
    The brief adds that a fridge may be petty and hold a
    grudge for years, and that can be very funny.

Candidate adjudication against those five criteria:
    * Landlord draft: "2 AM. The yogurt's lease expired
      in October and it still won't leave. I run a
      fridge, not a shelter." Eviction is fresh, but the
      landlord frame sits close to the union/meeting
      family already crowding the board, and the yogurt
      is a stock expired-food mascot.
    * Night-shift draft: "2 AM. Everyone else in this
      house is asleep. I'm the only one still on shift,
      humming so the milk doesn't die." Warm, but the
      punchline is a shrug, not a turn (criterion 2).
    * Bouncer draft, the winner: "2 AM. I work this door
      like a bouncer, checking every date. The expired
      milk still walks in like it owns the place. You
      let it." The fridge has a job with a door policy
      (criterion 3: it checks dates, it counts), the
      expired milk struts past it anyway (criterion 2's
      turn), and the last three words move the blame
      onto the human who keeps waving it in — the
      grudge the brief blesses. No museum, no union, no
      sad-food mascot (criterion 4), and 127 characters
      tell it in three short beats (criterion 5).

Why the winner's exact wording is locked:
    * "2 AM" opens like a shift log, so hour and speaker
      are settled before the joke.
    * "work this door like a bouncer" gives the fridge
      a profession in five words; "checking every date"
      is its bookkeeping, the counting criterion 3 wants.
    * "still walks in like it owns the place" makes the
      expired milk the villain with swagger, not a victim.
    * "You let it" is the whole complaint in three
      words: the bouncer is not angry at the milk, it is
      angry at the owner who overrides the door.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 139

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
HOUR_OPENING = "2 AM"
JOB = "work this door like a bouncer"
BOOKKEEPING = "checking every date"
VILLAIN = "expired milk still walks in like it owns the place"
BLAME = "You let it"

ENTRY = (
    "2 AM. I work this door like a bouncer, checking every date. "
    "The expired milk still walks in like it owns the place. "
    "You let it."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window, one line, clean UTF-8.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: the hour first, in the fridge's own voice.
    assert text.startswith(HOUR_OPENING)
    assert "I work" in text
    # Criterion 3: the fridge's bookkeeping — it checks dates.
    assert JOB in text and BOOKKEEPING in text
    assert text.index(JOB) < text.index(BOOKKEEPING)
    # Criterion 2: villain first, blame last, so the punchline
    # is the final turn and nothing follows it.
    assert VILLAIN in text and text.endswith(BLAME + ".")
    assert text.index(VILLAIN) < text.index(BLAME)
    # Second-pass hardening (added after the first local run,
    # which printed the entry cleanly but left the beat order
    # only implied): the door must be established before the
    # villain struts through it, and the blame must be the
    # shortest beat — three words, no trailing explanation.
    assert text.index("bouncer") < text.index("expired milk")
    assert len(BLAME.split()) == 3
    assert text.count("date") == 1
    # Criterion 4: none of the saturated families — no museum,
    # no union, no meeting, no diet, no door-left-open stock.
    lowered = text.lower()
    for stock in ("museum", "union", "meeting", "diet", "left open", "snack", "curating"):
        assert stock not in lowered, stock
    # Criterion 5: three short beats, told in one breath.
    assert text.count(".") == 4 and text.endswith(".")
    assert len(text.split()) <= 30, len(text.split())
    assert "!" not in text and "?" not in text and ";" not in text
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    # Report the beat count too: four beats (hour, job,
    # villain, blame) is the shape the adjudication locked,
    # and a silent drift should show up in the run log,
    # not only in the score.
    beats = checked.count(". ")
    print(f"wrote {path} ({len(checked)} chars, {beats + 1} beats)")


if __name__ == "__main__":
    main()
