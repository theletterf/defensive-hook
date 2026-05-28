#!/usr/bin/env python3
"""
Claude Code Stop hook: plays a random Chewbacca growl when negative feedback is detected.

Drop sound files into ~/.claude/chewbacca/ and one will be picked at random.
Falls back to macOS `say -v Trinoids` if the folder is empty or missing.
"""

import glob
import json
import os
import random
import re
import subprocess
import sys

SOUNDS_DIR = os.path.expanduser("~/.claude/chewbacca/")

# Individual negative words (score +1 each)
_NEGATIVE_WORDS = frozenset({
    "wrong", "incorrect", "mistake", "error", "bad", "terrible", "awful",
    "stupid", "useless", "broken", "fail", "failed", "failure", "hate",
    "frustrated", "frustrating", "ugh", "wtf", "damn", "dammit", "crap",
    "nope", "disappointed", "disappointing", "ridiculous", "nonsense",
    "garbage", "trash", "pathetic", "hopeless", "worse", "worst",
    "no", "stop", "not", "don't", "didn't", "doesn't", "isn't", "wasn't",
    "unhelpful", "missed", "forgot", "lied",
})

# Phrases (score +2 each — higher signal)
_NEGATIVE_PHRASES = (
    "that's not", "not what i", "you're wrong", "not right", "not correct",
    "doesn't work", "not working", "didn't work", "won't work",
    "this is wrong", "that is wrong", "still wrong", "still broken",
    "still not", "you missed", "you forgot", "you're mistaken",
    "that's incorrect", "not what i asked", "not what i wanted",
    "not what i meant", "that's bad", "this is bad", "that's broken",
    "totally wrong", "completely wrong", "you lied", "you made up",
    "that's garbage", "that's trash", "makes no sense",
)


def _last_user_text(transcript_path: str) -> str | None:
    if not transcript_path or not os.path.exists(transcript_path):
        return None
    last = None
    try:
        with open(transcript_path) as f:
            for raw in f:
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    entry = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if entry.get("type") != "user":
                    continue
                content = entry.get("message", {}).get("content", [])
                if isinstance(content, str):
                    last = content
                elif isinstance(content, list):
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            last = part.get("text", "")
    except Exception:
        return None
    return last


def _is_negative(text: str) -> bool:
    if not text:
        return False
    lower = text.lower()
    score = sum(2 for p in _NEGATIVE_PHRASES if p in lower)
    score += sum(1 for w in re.findall(r"\b\w+\b", lower) if w in _NEGATIVE_WORDS)
    return score >= 2


def _growl() -> None:
    sounds = glob.glob(os.path.join(SOUNDS_DIR, "*"))
    if sounds:
        subprocess.Popen(["afplay", random.choice(sounds)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        # Fallback: macOS text-to-speech with alien voice
        subprocess.Popen(["say", "-v", "Trinoids", "RRRAAAWWWRR mmmnnngghh"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    try:
        payload = json.loads(sys.stdin.read())
    except Exception:
        return
    transcript_path = payload.get("transcript_path")
    if _is_negative(_last_user_text(transcript_path)):
        _growl()


if __name__ == "__main__":
    main()
