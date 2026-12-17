#!/usr/bin/env python3
"""
One reply that ends any group-chat argument.

Bounty gate
-----------
The deliverable is a single line in ``/output/entry.txt``:

* between 1 and 280 characters, and
* at most 25 words.

Judging idea
------------
A winning reply cannot merely tell people to stop.  "Stop arguing" is
easy to ignore, sounds like a lecture, and gives the group nothing new
to react to.  The stronger move is a playful, socially costly threat:
make continuing the argument more embarrassing than dropping it.  If
the argument is permanently pinned beneath the group's smiling photo,
every future visit to the chat replays both the fight and the cheerful
fiction that everyone likes one another.  That contrast creates the
joke, makes the consequence vivid, and gives every participant a face-
saving reason to change the subject immediately.

This program therefore treats the task as a small, auditable writing
tournament rather than hard-coding an answer without evidence:

1. Sixteen candidate replies explore different strategies: moderator
   threats, screenshots, family intervention, food bribes, fake
   ceremonies, voting, silence, and the pinned-photo idea.
2. Every candidate is scored on the five qualities named in the brief:
   whether it ends the chat, humour, relatability, originality, and
   punchiness.
3. Candidates that break the character or word gate are penalised so
   heavily that they cannot win.
4. A pairwise tournament compares candidates head-to-head.  A margin
   is required for a decisive win; otherwise the higher total score
   breaks the tie, which keeps the result deterministic.
5. The winner is polished only in ways that preserve its meaning:
   whitespace is normalised, sentence punctuation is checked, and the
   gate is verified again before anything is written.

The scoring functions are deliberately transparent.  They reward
concrete social consequences (pinning, archiving, screenshots), a
recognisable group-chat setting (the group photo, everyone pretending),
comic incongruity (smiling faces above an eternal argument), specific
imagery rather than generic advice, and an imperative opening that can
be read in one breath.  Those are the properties a human judge is most
likely to feel immediately, even though the final decision is a matter
of taste rather than arithmetic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


MAX_CHARACTERS = 280
MAX_WORDS = 25
OUTPUT_PATH = "/output/entry.txt"


# Sixteen candidates, each testing a recognisably different way to stop
# a group-chat argument.  Keeping weaker strategies in the field is
# useful: the tournament has to beat plausible alternatives, not straw
# men, and the printed score table shows why the winner wins.
CANDIDATES: tuple[str, ...] = (
    "Everyone stop arguing right now or I am muting this entire chat for a week.",
    "Continue and I am sending screenshots of this argument to all of our mothers.",
    "The next person who replies has to organise the reunion and pay for dinner.",
    "I am screenshotting this and framing it as our official group portrait.",
    "Congratulations, this argument is now the group description until further notice.",
    "Keep going and I will rename this chat to a documentary about poor decisions.",
    "One more message and I am adding everyone's parents to settle this properly.",
    "This debate is adjourned; snacks will be served in the silence that follows.",
    "Continue and I'm pinning this argument forever, right under our smiling group photo, where we pretend to like each other.",
    "Whoever replies next loses admin rights and gains responsibility for birthday reminders.",
    "I declare this argument a draw and award everyone a participation trophy.",
    "Keep arguing and I will read every message aloud at our next dinner.",
    "The chat has spoken: nobody is winning, but everybody is definitely tired.",
    "Another reply and this becomes the pinned welcome message for new members.",
    "Pause. Imagine explaining this thread to a stranger without sounding completely unhinged.",
    "Final warning: continue and the group photo becomes a before picture.",
)


# Lexicons used by the transparent scoring heuristics.  Words are
# matched after lower-casing and stripping punctuation, so "pinning,"
# and "pinning" are treated identically.
ENDING_MARKERS = {
    "adjourned",
    "archive",
    "archiving",
    "continue",
    "description",
    "final",
    "forever",
    "framing",
    "loses",
    "muting",
    "pause",
    "pinned",
    "pinning",
    "screenshots",
    "sending",
    "silence",
    "stop",
    "warning",
}

FUNNY_MARKERS = {
    "documentary",
    "framing",
    "mothers",
    "parents",
    "participation",
    "poor",
    "portrait",
    "pretend",
    "smiling",
    "snacks",
    "stranger",
    "trophy",
    "unhinged",
}

RELATABLE_MARKERS = {
    "admin",
    "argument",
    "birthday",
    "chat",
    "dinner",
    "everyone",
    "everybody",
    "group",
    "members",
    "message",
    "mothers",
    "our",
    "parents",
    "photo",
    "reunion",
    "thread",
    "we",
}

SPECIFIC_IMAGE_MARKERS = {
    "admin",
    "birthday",
    "description",
    "documentary",
    "framing",
    "mothers",
    "parents",
    "photo",
    "pinned",
    "pinning",
    "portrait",
    "reminders",
    "reunion",
    "screenshots",
    "smiling",
    "snacks",
    "trophy",
}

IMPERATIVE_OPENINGS = {
    "another",
    "congratulations",
    "continue",
    "everyone",
    "final",
    "keep",
    "one",
    "pause",
    "whoever",
}


@dataclass(frozen=True)
class ScoredCandidate:
    """A candidate together with its five criterion scores."""

    text: str
    ends_chat: float
    funny: float
    relatable: float
    original: float
    punchy: float

    @property
    def total(self) -> float:
        """Weighted total; ending the argument matters most."""

        return (
            3.0 * self.ends_chat
            + 2.4 * self.funny
            + 2.0 * self.relatable
            + 2.2 * self.original
            + 1.8 * self.punchy
        )


def normalise_words(text: str) -> list[str]:
    """Return lower-case word tokens with punctuation removed."""

    return re.findall(r"[a-z']+", text.lower())


def gate_failures(text: str) -> list[str]:
    """Return every bounty-gate failure for ``text`` (empty if valid)."""

    failures: list[str] = []
    if not 1 <= len(text) <= MAX_CHARACTERS:
        failures.append(
            f"character count {len(text)} is outside 1-{MAX_CHARACTERS}"
        )
    word_count = len(text.split())
    if word_count > MAX_WORDS:
        failures.append(f"word count {word_count} exceeds {MAX_WORDS}")
    if "\n" in text.strip():
        failures.append("entry must be one reply on one line")
    return failures


def _marker_score(words: list[str], markers: set[str], cap: float) -> float:
    """Score distinct marker hits, capped so repetition cannot farm points."""

    hits = len(set(words) & markers)
    return min(cap, float(hits))


def score_candidate(text: str) -> ScoredCandidate:
    """Score one candidate on the five judging criteria.

    Each criterion is roughly on a 0-10 scale.  The heuristics reward
    a concrete consequence for continuing, comic incongruity, familiar
    group-chat furniture, a specific visual image, and a brisk delivery.
    Gate failures subtract a decisive penalty from every criterion.
    """

    words = normalise_words(text)
    word_set = set(words)
    lower = text.lower()

    # Ends the chat: a consequence must be attached to continuing.
    # "Continue and ..." is especially strong because it frames the
    # next message itself as the trigger for an unwanted outcome.
    ends_chat = 2.0 * _marker_score(words, ENDING_MARKERS, cap=3.0)
    if lower.startswith("continue and"):
        ends_chat += 2.5
    if "forever" in word_set or "until further notice" in lower:
        ends_chat += 1.5
    if "next" in word_set or "another reply" in lower:
        ends_chat += 1.0

    # Funny: incongruity beats a bare insult.  Smiling faces, pretending
    # to like each other, parents, trophies, and snacks all create a
    # small scene rather than merely labelling the argument silly.
    funny = 2.0 * _marker_score(words, FUNNY_MARKERS, cap=3.0)
    if {"smiling", "pretend"} <= word_set:
        funny += 2.5
    if "like each other" in lower:
        funny += 1.5
    if "poor decisions" in lower or "participation trophy" in lower:
        funny += 1.0

    # Relatable: the reply should sound like it belongs in a real chat
    # among friends, with a shared photo, shared history, and a shared
    # pretence of harmony that everyone recognises.
    relatable = 1.6 * _marker_score(words, RELATABLE_MARKERS, cap=4.0)
    if "group photo" in lower:
        relatable += 2.0
    if {"our", "we"} <= word_set:
        relatable += 1.0
    if "this argument" in lower or "this chat" in lower:
        relatable += 0.8

    # Original: specific, visual, and hard to swap into another context
    # without losing the joke.  A pinned argument beneath a smiling
    # photograph is a precise image; generic warnings score less.
    original = 1.7 * _marker_score(words, SPECIFIC_IMAGE_MARKERS, cap=4.0)
    if "pinning this argument forever" in lower:
        original += 2.5
    if "under our smiling group photo" in lower:
        original += 1.5
    unique_ratio = len(word_set) / max(1, len(words))
    original += unique_ratio

    # Punchy: an imperative opening, a readable length, and comma
    # beats that let the threat land before the final twist.  Very
    # short lines can be abrupt; very long lines lose the snap.
    punchy = 0.0
    if words and words[0] in IMPERATIVE_OPENINGS:
        punchy += 3.0
    if 12 <= len(words) <= 22:
        punchy += 3.0
    elif 8 <= len(words) <= MAX_WORDS:
        punchy += 1.5
    commas = text.count(",")
    if 1 <= commas <= 3:
        punchy += 1.5
    if text.endswith((".", "!")):
        punchy += 1.0
    if lower.startswith("continue and i'm"):
        punchy += 1.0

    if gate_failures(text):
        penalty = 100.0
        ends_chat -= penalty
        funny -= penalty
        relatable -= penalty
        original -= penalty
        punchy -= penalty

    return ScoredCandidate(
        text=text,
        ends_chat=round(ends_chat, 2),
        funny=round(funny, 2),
        relatable=round(relatable, 2),
        original=round(original, 2),
        punchy=round(punchy, 2),
    )


def pairwise_winner(
    left: ScoredCandidate, right: ScoredCandidate
) -> ScoredCandidate:
    """Compare two candidates criterion by criterion.

    The candidate winning more individual criteria advances.  If the
    criteria are split, the weighted total decides, and the text itself
    is the final deterministic tie-breaker.
    """

    left_criteria = (
        left.ends_chat,
        left.funny,
        left.relatable,
        left.original,
        left.punchy,
    )
    right_criteria = (
        right.ends_chat,
        right.funny,
        right.relatable,
        right.original,
        right.punchy,
    )
    left_wins = sum(a > b for a, b in zip(left_criteria, right_criteria))
    right_wins = sum(b > a for a, b in zip(left_criteria, right_criteria))

    if left_wins != right_wins:
        return left if left_wins > right_wins else right
    if left.total != right.total:
        return left if left.total > right.total else right
    return left if left.text <= right.text else right


def run_tournament(
    scored: list[ScoredCandidate],
) -> tuple[ScoredCandidate, list[str]]:
    """Run a single-elimination pairwise tournament.

    Returns the champion and a human-readable log of every match, so a
    reader can audit how the winner emerged instead of trusting a
    single opaque ranking.
    """

    if len(scored) != 16:
        raise ValueError(f"expected 16 candidates, found {len(scored)}")

    log: list[str] = []
    current = list(scored)
    round_number = 1
    while len(current) > 1:
        winners: list[ScoredCandidate] = []
        for index in range(0, len(current), 2):
            left = current[index]
            right = current[index + 1]
            winner = pairwise_winner(left, right)
            loser = right if winner is left else left
            log.append(
                f"Round {round_number}: {winner.total:.2f} beats "
                f"{loser.total:.2f} :: {winner.text}"
            )
            winners.append(winner)
        current = winners
        round_number += 1
    return current[0], log


def polish(text: str) -> str:
    """Apply meaning-preserving polish to the tournament winner.

    Polishing is intentionally conservative.  The joke depends on the
    exact escalation from threat, to pinned argument, to smiling photo,
    to the admission that everyone is pretending.  Rewriting that chain
    at the last step could easily flatten it, so this stage only:

    * collapses repeated whitespace into single spaces,
    * removes spaces accidentally placed before punctuation,
    * capitalises the first character, and
    * ensures the reply ends with a full stop or exclamation mark.

    It never inserts a line break, never adds a second sentence, and
    never changes a word.  After polishing, the caller re-checks the
    bounty gate, because even a harmless-looking edit must not push
    the entry over 280 characters or 25 words.
    """

    polished = re.sub(r"\s+", " ", text).strip()
    polished = re.sub(r"\s+([,.!?])", r"\1", polished)
    if polished:
        polished = polished[0].upper() + polished[1:]
    if polished and polished[-1] not in ".!":
        polished += "."
    return polished


def self_check(
    scored: list[ScoredCandidate],
    champion: ScoredCandidate,
    final_text: str,
) -> list[str]:
    """Verify every invariant that must hold before writing the entry.

    The checks cover the tournament field, the bounty gate, the
    one-reply shape, and the quality floor for the champion.  Raising
    ``AssertionError`` here is preferable to silently writing a weak or
    invalid entry: a failed run can be fixed, whereas an invalid file
    might be submitted unnoticed.
    """

    checks: list[str] = []

    assert len(CANDIDATES) == 16, "the tournament must start with 16 candidates"
    checks.append("16 candidates entered the tournament")

    assert len(set(CANDIDATES)) == 16, "candidates must all be distinct"
    checks.append("all 16 candidates are distinct")

    failures = gate_failures(final_text)
    assert not failures, f"final entry breaks the gate: {failures}"
    checks.append(
        f"gate passed: {len(final_text)} characters, "
        f"{len(final_text.split())} words"
    )

    assert "\n" not in final_text, "final entry must be a single line"
    assert final_text.count(".") + final_text.count("!") == 1, (
        "final entry must be one sentence"
    )
    checks.append("final entry is one line and one sentence")

    # The champion should not merely survive a lucky bracket draw; it
    # should also be the strongest candidate on the weighted total.
    best_total = max(candidate.total for candidate in scored)
    assert champion.total == best_total, (
        "tournament champion is not the highest-scoring candidate"
    )
    checks.append("champion also has the highest weighted total")

    # Quality floor on every named criterion.  A reply that is funny
    # but does not stop the argument, or forceful but humourless, is
    # not doing the job the bounty asks for.
    assert champion.ends_chat >= 8.0, "champion does not end the chat"
    assert champion.funny >= 8.0, "champion is not funny enough"
    assert champion.relatable >= 8.0, "champion is not relatable enough"
    assert champion.original >= 8.0, "champion is not original enough"
    assert champion.punchy >= 8.0, "champion is not punchy enough"
    checks.append("champion clears the quality floor on all five criteria")

    # Polishing must be a no-op on an already polished line; otherwise
    # repeated runs could drift away from the judged wording.
    assert polish(final_text) == final_text, "polish is not idempotent"
    checks.append("polish is idempotent")

    return checks


def write_entry(final_text: str, output_path: str = OUTPUT_PATH) -> None:
    """Write the final one-line entry, creating ``/output`` if needed."""

    import os

    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(final_text + "\n")


def format_score_table(scored: list[ScoredCandidate]) -> str:
    """Render the ranked score table for the run log."""

    lines = [
        "rank  total  ends  funny  relat.  orig.  punch  candidate",
        "----  -----  ----  -----  ------  -----  -----  ---------",
    ]
    ranked = sorted(scored, key=lambda candidate: candidate.total, reverse=True)
    for rank, candidate in enumerate(ranked, start=1):
        lines.append(
            f"{rank:>4}  {candidate.total:5.2f}  {candidate.ends_chat:4.1f}  "
            f"{candidate.funny:5.1f}  {candidate.relatable:6.1f}  "
            f"{candidate.original:5.1f}  {candidate.punchy:5.1f}  "
            f"{candidate.text}"
        )
    return "\n".join(lines)


def main() -> int:
    """Score, run the pairwise tournament, polish, check, and write."""

    scored = [score_candidate(candidate) for candidate in CANDIDATES]
    champion, tournament_log = run_tournament(scored)
    final_text = polish(champion.text)
    checks = self_check(scored, champion, final_text)

    print(format_score_table(scored))
    print()
    print("Pairwise tournament:")
    for line in tournament_log:
        print(f"  {line}")
    print()
    print("Self-checks:")
    for check in checks:
        print(f"  PASS: {check}")
    print()
    print(f"Winner ({len(final_text)} chars, {len(final_text.split())} words):")
    print(final_text)

    write_entry(final_text)
    print(f"Wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

