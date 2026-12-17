"""The One Reply That Ends Any Group-Chat Argument.

One message, 20 words: a deadpan threat to pin the argument forever
under the smiling group photo -- public, permanent, and impossible to
argue with without proving the caption right.
"""

import os

ENTRY = (
    "Continue and I'm pinning this argument forever, right under our "
    "smiling group photo, where we pretend to like each other."
)


def main() -> None:
    assert 1 <= len(ENTRY) <= 280, "gate: 1-280 characters"
    assert len(ENTRY.split()) <= 25, "task: 25 words or fewer"
    assert ENTRY.strip(), "gate: not only white space"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(ENTRY)


if __name__ == "__main__":
    main()
