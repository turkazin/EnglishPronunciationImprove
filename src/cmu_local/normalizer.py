# src/cmudict/normalizer.py
import re

def normalize_word_for_lookup(word: str) -> str:
    """
    Normalize token for CMUdict lookup.
    """
    w = word.strip()

    # Normalize apostrophes to ASCII
    w = w.replace("’", "'").replace("‘", "'")

    # Normalize quotes
    w = w.replace("“", '"').replace("”", '"')

    # Uppercase (CMUdict uses uppercase keys)
    w = w.upper()

    # Remove leading/trailing non-letters (except apostrophe)
    w = re.sub(r"^[^A-Z']+|[^A-Z']+$", "", w)
    w = w.replace("’", "'")

    return w


