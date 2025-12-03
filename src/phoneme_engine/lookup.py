# src/phoneme_engine/lookup.py
from src.cmu_local.normalizer import normalize_word_for_lookup
from .g2p_fallback import g2p_lookup

def word_to_phonemes(word: str, cmu_dict):
    """
    Convert single word to phonemes using:
    - CMUdict first
    - G2P fallback
    Returns (phonemes, source)
    """
    norm = normalize_word_for_lookup(word)
    if not norm:
        return [], "invalid"

    # Lookup in CMU dictionary
    cmu_phonemes = cmu_dict.get(norm)
    if cmu_phonemes:
        return cmu_phonemes

    # fallback
    return g2p_lookup(word)
