import Levenshtein


def calculate_similarity(word1, word2):
    """
    Calculate how similar two words are (0.0 to 1.0)
    
    Args:
        word1: First word
        word2: Second word
        
    Returns:
        Similarity score (1.0 = identical, 0.0 = completely different)
    """
    word1 = word1.lower()
    word2 = word2.lower()
    
    if word1 == word2:
        return 1.0
    
    distance = Levenshtein.distance(word1, word2)
    max_len = max(len(word1), len(word2))
    
    if max_len == 0:
        return 0.0
    
    return 1.0 - (distance / max_len)


def build_hybrid_transcript(expected_text, asr_transcription, threshold=0.75):
    """
    Build modified transcript for Gentle by comparing expected vs ASR text
    
    Args:
        expected_text: Original text user should say
        asr_transcription: What your ASR heard
        threshold: Similarity threshold (default 0.65)
                  Above this = mispronounced (include in transcript)
                  Below this = wrong word (exclude from transcript)
    
    Returns:
        Dictionary with:
        - 'transcript': Modified transcript string for Gentle
        - 'word_info': List of info about each word
    """
    expected_words = expected_text.lower().split()
    asr_words = asr_transcription.lower().split()
    
    # Simple word-by-word comparison (assuming same length or close)
    modified_words = []
    word_info = []
    
    max_len = max(len(expected_words), len(asr_words))
    
    for i in range(max_len):
        expected = expected_words[i] if i < len(expected_words) else None
        actual = asr_words[i] if i < len(asr_words) else None
        
        if expected is None:
            # Extra word from user
            word_info.append({
                'expected': '[none]',
                'actual': actual,
                'similarity': 0.0,
                'status': 'extra',
                'include': False
            })
            
        elif actual is None:
            # User skipped this word
            word_info.append({
                'expected': expected,
                'actual': '[skipped]',
                'similarity': 0.0,
                'status': 'skipped',
                'include': False
            })
            
        else:
            # Both words exist - compare them
            similarity = calculate_similarity(expected, actual)
            
            if similarity >= threshold:
                # Similar enough - include in transcript
                status = 'correct' if similarity == 1.0 else 'mispronounced'
                modified_words.append(expected)
                include = True
            else:
                # Too different - exclude from transcript
                status = 'wrong_word'
                include = False
            
            word_info.append({
                'expected': expected,
                'actual': actual,
                'similarity': similarity,
                'status': status,
                'include': include
            })
    
    modified_transcript = ' '.join(modified_words)
    
    return {
        'transcript': modified_transcript,
        'word_info': word_info
    }