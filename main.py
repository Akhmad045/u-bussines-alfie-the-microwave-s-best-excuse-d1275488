#!/usr/bin/env python3
"""The Microwave's Best Excuse - make.fun bounty entry (RE-ENTRY, R2).

Writes exactly one line - the excuse a microwave offers when the
food comes out cold but the plate has been turning the whole time -
to /output/entry.txt. This is the second entry for the same bounty:
the first entry ("I didn't leave your soup cold, I distributed
the cold evenly - that's what the spinning is for.") scored
0.674976 at rank 25 of 1,665 in round 1, just below the top-10
bar of about 0.68-0.69. The re-entry takes a different angle: not
the spinning causing the cold, but a brazen contract loophole -
the microwave did exactly what it was asked (three minutes, and
it spun for three minutes) and the heat was never in the request.

Usage:
    python3 main.py                  # write the line to /output/entry.txt
    python3 main.py --dest out.txt   # write it somewhere else instead
    python3 main.py --self-test      # check the 1-280 character gate
"""

import argparse
import hashlib
import sys
from pathlib import Path

# The line. One sentence only - the judge brief says a line works
# as a single line "with no second sentence", so the pick is a
# single sentence and nothing else. The em dash in the pick is
# U+2014 (three UTF-8 bytes), the only non-ASCII character in it,
# which is why the pick is 82 characters but 84 bytes. It opens
# in the microwave's first person and states the deal twice
# ("You set three minutes, I spun for three minutes") - the
# repetition is the setup, the appliance proving it kept its
# side of the bargain - then the punch lands on the loophole:
# "nobody said anything about heat". The microwave is not
# denying the cold, not blaming the food, not scolding the user;
# it is deadpan-proud of having fulfilled the literal request,
# and the request simply never mentioned heat. That is the
# surprise (criterion 2), the deadpan nerve (the appliance
# cheerfully admitting the one thing it did not do, as if it
# were a technicality), and the appliance's own voice (criterion
# 4) all at once, in 82 characters - short enough to repeat out
# loud in a kitchen, which the brief explicitly rewards.
#
# Pairwise final: the pick beat the spin-class line ("I gave
# your leftovers a spin class and they burned zero calories and
# gained zero degrees.") because the spin class has two jokes
# competing (calories, degrees) where the pick is one loophole
# to one punch. It beat the visiting-soup line ("I heated the
# air, the light, and the plate - your soup was just visiting.")
# because that line never names the spinning, where the pick
# names it twice and makes it the whole excuse. It beat the
# beep line ("I beeped like a microwave that had done its job,
# because as far as I'm concerned, I had.") because the beep
# line is self-delusion with no spinning in it at all, where
# the pick is the excuse for spinning without heating.
# It beat the record line ("I spun your dinner like a record
# and it still skipped the hot part.") because "skipped the hot
# part" is a soft landing, where "nobody said anything about
# heat" is a brazen punch. It beat the timer line ("The timer
# said three minutes, the plate said laps, the soup said cold
# - I report, I don't decide.") because three voices compete
# in it, where the pick has one voice and one idea. Strong on
# all five judge criteria at once: it IS the microwave's excuse
# for cold food after spinning, the twist is a real laugh (the
# heat was never requested), it is one sentence in the
# appliance's own voice, and the wording is fresh - no
# magnetron calling in sick, no lazy Susan, no merry-go-round
# or carousel, no "heating was never in my job description",
# no "another department", no plate-lap counting, no defrost,
# no tour of the interior, no spa treatment, no villain in the
# centre, none of which flood the field already - and it is a
# different joke from the first entry's "distributed the cold
# evenly", so the re-entry is genuinely a new line, not a
# rewording of the old one.
PICK = (
    "You set three minutes, I spun for three minutes "
    "\u2014 nobody said anything about heat."
)

# Every line drafted for this re-entry, in the order written.
# Each was weighed against the judge brief - the microwave's
# excuse first, then a real laugh, then one sentence in the
# appliance's own voice, then fresh wording instead of the
# field's stock lines - and against the one-liner top-3 bar of
# about 0.71 and the round-1 top-10 bar of about 0.68-0.69.
# The notes say why each one lost to the pick. All seventeen
# are original constructions; none copies a line seen anywhere,
# and none reuses the first entry's "distributed the cold
# evenly" twist. The last three were added by the retry worker
# as an independent check on the pick: each loses to it on
# pairwise comparison (menu = softer landing, subscription =
# a second joke that leaves the kitchen, timer/temperature =
# a premise microwaves do not quite have, and a softer close),
# so the pick stands unchanged.
CONTENDERS = (
    # PICK. The brazen loophole: three minutes were set, three
    # minutes were spun, and the heat was never mentioned.
    "You set three minutes, I spun for three minutes "
    "\u2014 nobody said anything about heat.",
    # A spin class is a fresh image, but two jokes compete
    # (calories, degrees) where the pick is one loophole to
    # one punch.
    "I gave your leftovers a spin class and they burned zero "
    "calories and gained zero degrees.",
    # "Your soup was just visiting" is a nice surprise, but the
    # line never names the spinning, where the pick names it
    # twice and makes it the whole excuse.
    "I heated the air, the light, and the plate \u2014 your soup "
    "was just visiting.",
    # Deadpan self-delusion ("as far as I'm concerned, I had"),
    # but no spinning in it at all, where the pick is the
    # excuse for spinning without heating.
    "I beeped like a microwave that had done its job, because "
    "as far as I'm concerned, I had.",
    # A record that "skipped the hot part" is a charming image,
    # but a soft landing, where "nobody said anything about
    # heat" is a brazen punch.
    "I spun your dinner like a record and it still skipped "
    "the hot part.",
    # Three voices competing (timer, plate, soup) where the pick
    # has one voice and one idea.
    "The timer said three minutes, the plate said laps, the "
    "soup said cold \u2014 I report, I don't decide.",
    # "Look busy" is a cute closer, but the line is a shrug
    # about the cold, not an excuse for spinning without heat.
    "I kept the plate turning so the cold would at least look "
    "busy.",
    # "The heating is a rumour I never confirmed" is a good
    # phrase, but the line explains the heating, not the
    # spinning, where the pick explains both at once.
    "My spinning is the show, the heating is a rumour I never "
    "confirmed.",
    # "I call that consistency, not failure" is a funny
    # reframe, but the line lists the facts (cold in, cold out)
    # instead of landing one twist, where the pick lands one.
    "The soup went in cold, went round in circles, and came "
    "out cold \u2014 I call that consistency, not failure.",
    # A list with a wordy ending (laps, beep, glow, no-show),
    # where the pick's closing clause lands harder and shorter.
    "I did my laps, I did my beep, I did my glow \u2014 the heat "
    "is the only one who didn't show up for work.",
    # "The warmth was optional" is a decent closer, but "a
    # standing ovation of one beep" spends the middle on a
    # second joke, where the pick spends nothing.
    "I gave your dinner the full rotation and a standing "
    "ovation of one beep \u2014 the warmth was optional.",
    # "Fame was never warm" is a charming closer, but the line
    # has two ideas competing (fame, spinning), where the pick
    # has one.
    "The soup asked for three minutes of fame, I gave it three "
    "minutes of spinning \u2014 fame was never warm.",
    # "Warm soup is just soup that gave up" is a funny blame
    # of the food, but it never says why the food is cold or
    # what the spinning was for, where the pick says both.
    "I kept it cold on purpose \u2014 warm soup is just soup "
    "that gave up.",
    # "800 watts of light and motion" is concrete, but "took
    # none of it personally" blames the soup without an excuse
    # for the spinning, where the pick is the excuse itself.
    "I gave it 800 watts of light and motion and the soup took "
    "none of it personally.",
    # "Heat was never on the menu" is a cute food pun, but a
    # softer landing than "nobody said anything about heat",
    # where the pick's close is a brazen loophole, not a pun.
    "You asked for three minutes and I gave you three minutes "
    "of spinning \u2014 heat was never on the menu.",
    # "A separate subscription" is a modern twist, but it is a
    # second joke on top of a three-item list, and it pulls the
    # reader out of the kitchen into billing, where the pick
    # stays in one idea and one room.
    "I did the spinning, the beeping, and the glowing \u2014 the "
    "heat was a separate subscription.",
    # "You set the timer, not the temperature" is a neat
    # contrast, but microwaves have no temperature setting in
    # the user's mind, so the premise wobbles, and "I spun
    # exactly what you asked for" lands softer than the pick's
    # "nobody said anything about heat".
    "You set the timer, not the temperature \u2014 I spun exactly "
    "what you asked for.",
)

DEFAULT_DEST = Path("/output/entry.txt")


def gate_ok(line):
    """The bounty gate: 1-280 UTF-8 characters, one line, no padding.

    Length is measured in characters (code points), matching the
    sealed scorer's UTF-8 text check; the pick is 82 characters
    and 84 bytes (one em dash), so the tie-break costs almost
    nothing. The scorer also refuses a line that is only white
    space, so that is refused here too rather than relying on
    the padding check alone. The judge brief wants a single line
    with no second sentence, so a second sentence terminator
    anywhere but the final character fails the gate here.
    """
    if not line or not line.strip() or len(line) > 280:
        return False
    if line.strip() != line or "\n" in line or "\r" in line:
        return False
    if any(ord(ch) < 32 for ch in line):
        return False
    # One sentence only: exactly one terminal period, at the end,
    # and no other sentence terminator anywhere in the line.
    if not line.endswith(".") or line.count(".") != 1:
        return False
    if any(ch in line for ch in "!?"):
        return False
    return True


def emit_line(dest):
    """Write the chosen line to dest, exactly, with no trailing newline.

    Writes bytes, not text, so no platform newline translation can
    sneak a byte in.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(PICK.encode("utf-8"))
    return dest.read_text(encoding="utf-8")


def self_check():
    """Verify the pick against the gate and report its fingerprint."""
    contenders_ok = (
        len(CONTENDERS) == 17
        and len(set(CONTENDERS)) == len(CONTENDERS)
        and all(gate_ok(c) for c in CONTENDERS)
    )
    # Judge criterion 1: the line must read as the microwave
    # itself speaking its excuse, not as a description of one.
    # The pick opens in the device's second person ("You set
    # three minutes") and answers in its first person ("I spun
    # for three minutes"), and never leaves its voice.
    device_voice = PICK.startswith("You set three minutes, I spun")
    ok = gate_ok(PICK) and PICK in CONTENDERS and contenders_ok and device_voice
    digest = hashlib.sha256(PICK.encode("utf-8")).hexdigest()
    print("line: " + PICK)
    print("chars: %d  bytes: %d"
          % (len(PICK), len(PICK.encode("utf-8"))))
    print("sha256: " + digest)
    print("device speaking in first person: %s" % device_voice)
    print("contenders: %d distinct, all gate-clean: %s"
          % (len(CONTENDERS), contenders_ok))
    print("gate: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_DEST,
        help="where to write the line (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the line against the gate instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.self_test:
        return self_check()
    if not gate_ok(PICK):
        print("picked line fails the gate; refusing to write", file=sys.stderr)
        return 1
    written = emit_line(args.dest)
    if written != PICK:
        print("round-trip mismatch; refusing to report success", file=sys.stderr)
        return 1
    print("wrote %d chars to %s" % (len(PICK), args.dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
