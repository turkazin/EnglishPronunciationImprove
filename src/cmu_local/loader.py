# src/cmudict/loader.py
import re

def load_cmudict(path):
    """
    Loads CMUdict plaintext file.
    Compatible with Python 3.13.
    Handles:
    - apostrophe words
    - dot-words (a.)
    - hyphens (x-ray)
    - digits in words
    - BOM
    """
    cmu = {}

    entry_re = re.compile(r"^(\S+?)(?:\(\d+\))?\s+(.+)$")

    with open(path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()

            if not line or line.startswith(";;;"):
                continue

            # remove inline comments after #
            if "#" in line:
                line = line.split("#", 1)[0].strip()
                if not line:
                    continue

            m = entry_re.match(line)
            if not m:
                continue

            word, phones = m.groups()

            # remove BOM
            word = word.lstrip("\ufeff")

            # delete stress numbers: AH0 -> AH
            phones = [p.rstrip("012") for p in phones.split()]

            cmu[word.upper()] = phones

    return cmu
