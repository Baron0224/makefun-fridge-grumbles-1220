#!/usr/bin/env python3
"""Fridge-at-2-AM complaint entry: the museum of decisions.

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
    * Door draft: "Third time tonight you've opened me to
      check. The cheese hasn't moved, your willpower
      hasn't either, and I'm still holding 38 degrees."
      Clean turn, but it is built on being left open and
      re-opened, the exact stock frame criterion 4 warns
      against, and the judge has heard the willpower half
      before.
    * Raccoon draft: "I keep your leftovers at 38 degrees
      all night and you repay me by eating them over the
      sink at 2 AM like a raccoon with a mortgage." The
      raccoon image is the biggest single laugh of the
      three, but the fridge is narrating the human more
      than counting its own grievance (criterion 3), and
      midnight-snack framing is stock-adjacent
      (criterion 4).
    * Museum draft, the winner: "2 AM, day nine of that
      takeout at 38 degrees. I'm not storing food anymore
      — I'm curating the museum of your decisions." The
      timestamp puts the complaint at 2 AM in the first
      three characters (criterion 1). The punchline is a
      job change, storing to curating, that lands in one
      pass (criterion 2). Day-counting and the exact
      temperature are the fridge counting what it keeps,
      petty and grudge-holding (criterion 3). A takeout
      curated like a museum exhibit is a specific moment
      nobody else's fridge has filed (criterion 4), and
      23 words tell it with no slack (criterion 5).

Why the winner's exact wording is locked:
    * "2 AM" opens the line like a log entry, so the
      hour and the speaker are settled before the joke.
    * "day nine" plus "38 degrees" is the fridge's own
      bookkeeping: it has been counting, which is the
      grudge the brief blesses.
    * "not storing food anymore" turns the complaint
      from a grumble into a resignation letter.
    * "curating the museum of your decisions" closes on
      the reframe: the leftovers are exhibits, and the
      fridge has been keeping the receipts.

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
RESIGNATION = "I'm not storing food anymore"
PUNCHLINE = "curating the museum of your decisions"

ENTRY = (
    "2 AM, day nine of that takeout at 38 degrees. "
    "I'm not storing food anymore — "
    "I'm curating the museum of your decisions."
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
    assert "I'm" in text
    # Criterion 3: the fridge counting what it keeps —
    # the day count and the temperature, in that order.
    assert DAY_COUNT in text and TEMPERATURE in text
    assert text.index(DAY_COUNT) < text.index(TEMPERATURE)
    # Criterion 2: resignation before reframe, so the
    # punchline arrives as the turn, not the setup.
    assert RESIGNATION in text and PUNCHLINE in text
    assert text.index(RESIGNATION) < text.index(PUNCHLINE)
    # Criterion 4: no stock frames — no diet, no door
    # left open, no generic snack shrug.
    lowered = text.lower()
    for stock in ("diet", "left open", "close the door", "snack"):
        assert stock not in lowered, stock
    # Criterion 5: quick enough to land in one breath.
    assert len(text.split()) <= 26, len(text.split())
    # Second-pass hardening (added after the first local
    # run): exactly two beats — the timestamped setup and
    # the punchline — joined by a single em dash, the
    # takeout named as the exhibit, and the verb chain
    # (storing -> curating) kept in order so the job
    # change reads as one turn, not two jokes.
    assert text.count(".") == 2 and text.endswith(".")
    assert text.count("—") == 1
    assert "takeout" in text and "museum" in text
    assert text.index("storing") < text.index("curating")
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
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
