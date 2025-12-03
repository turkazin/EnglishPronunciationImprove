# src/phoneme_engine/text_to_phonemes.py
import re
from .lookup import word_to_phonemes

def text_to_phonemes(text: str, cmu_dict):
    """
    Convert full text into phonemes word-by-word.
    Returns a list of dictionaries:
        {
            "word": ...,
            "phonemes": [...]
        }
    """
    words = re.findall(r"[A-Za-z']+", text)
    results = []

    for w in words:
        ph, src = word_to_phonemes(w, cmu_dict)
        results.append({
            "word": w,
            "phonemes": ph
        })

    return results
