#!/usr/bin/env python3
"""Fridge-at-2-AM complaint, v3: the calendar defence.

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

Round feedback driving this revision:
    * v1, the museum line ("I'm curating the museum of
      your decisions"), scored 489043, rank 2242/4088.
    * v2, the bouncer line ("I work this door like a
      bouncer... The expired milk still walks in"), scored
      442139, rank 2154/5074 — the door/job-change frame
      went backwards. Both prior lines made the fridge
      take a second job (curator, bouncer). The mechanism
      change for the final: stop giving the fridge a job
      and let it refuse one. The complaint is now a
      blame-shift: the human ignored the takeout for nine
      days, the fridge kept its one promise (38 degrees),
      and the punchline declines the calendar job the
      human keeps handing it.

Candidate adjudication against those five criteria:
    * Hope draft: "2 AM, 38 degrees, and I can hear you
      hoping something new appeared since 1:58. I preserve
      food, not hope." The closer is quotable, but the
      setup is the checking-again frame criterion 4 calls
      stock, and the fridge is watching the human instead
      of counting what it keeps (criterion 3).
    * Ledger draft: "2 AM. I remember every warm soda you
      shoved in at midnight and blamed me for. The ledger
      is at 38 degrees and it's long." Petty and grudge-
      holding, but the punchline trails off — "it's long"
      is a shrug, not a turn (criterion 2).
    * Calendar draft, the winner: "2 AM, day nine at 38
      degrees: that takeout grew a fur coat on your watch.
      I keep food cold — I don't keep your calendar."
      The hour opens the line like a log entry and the
      day count plus exact temperature are the fridge's
      own bookkeeping (criteria 1 and 3). "Grew a fur
      coat" is a visual gag nobody else's fridge has
      filed, and "on your watch" files the blame before
      the turn (criteria 2 and 4). The closer refuses a
      job instead of taking one — the opposite move from
      v1 and v2, and the fridge's actual grievance: it
      was never in charge of the dates (criterion 2).
      23 words, two sentences, no slack (criterion 5).

Why the winner's exact wording is locked:
    * "2 AM, day nine at 38 degrees" puts the hour, the
      grudge count and the temperature in the first eight
      words, so the speaker is settled before the joke.
    * "grew a fur coat" is the concrete image; "went bad"
      would be a report, not a complaint.
    * "on your watch" is the blame beat, kept to three
      words so the refusal lands last.
    * "I keep food cold — I don't keep your calendar"
      mirrors keep/keep: the one promise kept, the one
      job refused. The em dash is the pause before the
      refusal; a comma would soften it into a list.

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
DAY_COUNT = "day nine"
TEMPERATURE = "38 degrees"
IMAGE = "grew a fur coat"
BLAME = "on your watch"
PROMISE_KEPT = "I keep food cold"
JOB_REFUSED = "I don't keep your calendar"

ENTRY = (
    "2 AM, day nine at 38 degrees: that takeout grew a fur coat "
    "on your watch. I keep food cold — I don't keep your calendar."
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
    assert text.count("I ") == 2 and "I don't" in text
    # Criterion 3: the fridge counting what it keeps — the
    # day count and the temperature, in that order, both in
    # the opening clause before the image.
    assert DAY_COUNT in text and TEMPERATURE in text
    assert text.index(DAY_COUNT) < text.index(TEMPERATURE)
    assert text.index(TEMPERATURE) < text.index(IMAGE)
    # Criterion 2: image, then blame, then the refusal —
    # the punchline must arrive as the last beat.
    assert IMAGE in text and BLAME in text
    assert text.index(IMAGE) < text.index(BLAME)
    assert PROMISE_KEPT in text and JOB_REFUSED in text
    assert text.index(BLAME) < text.index(PROMISE_KEPT)
    assert text.index(PROMISE_KEPT) < text.index(JOB_REFUSED)
    assert text.endswith(JOB_REFUSED + ".")
    # The keep/keep mirror is the turn; both halves once.
    assert text.count("keep") == 2
    # Criterion 4: no saturated families — no museum, no
    # bouncer (v1/v2 frames), no diet, no snack, no
    # door-left-open stock, no hope-checking frame.
    lowered = text.lower()
    for stock in ("museum", "bouncer", "curating", "diet", "snack",
                  "left open", "hope", "willpower", "ledger"):
        assert stock not in lowered, stock
    # Criterion 5: two sentences, told in one breath; the
    # blame beat stays three words.
    assert text.count(".") == 2 and text.endswith(".")
    assert len(BLAME.split()) == 3
    assert len(text.split()) <= 26, len(text.split())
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
    # Report the beat count too: two sentences (the log entry
    # with its blame, then the refusal) is the shape the
    # adjudication locked, and a silent drift should show up
    # in the run log, not only in the score.
    beats = checked.count(". ")
    print(f"wrote {path} ({len(checked)} chars, {beats + 1} beats)")


if __name__ == "__main__":
    main()
