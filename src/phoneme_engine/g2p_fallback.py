# src/phoneme_engine/g2p_fallback.py
from g2p_en import G2p
import nltk
try:
    nltk.data.find("taggers/averaged_perceptron_tagger_eng")
except LookupError:
    print("Downloading NLTK POS tagger (1 time only)...")
    nltk.download("averaged_perceptron_tagger_eng")

g2p = G2p()

def g2p_lookup(word: str):
    """
    G2P fallback phonemizer.
    Returns list of uppercase phonemes.
    """
    # g2p outputs mixed tokens, keep only alphabetic
    raw = g2p(word.lower())
    return [tok.upper() for tok in raw if tok.isalpha()]
