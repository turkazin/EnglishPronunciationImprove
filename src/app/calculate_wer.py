from jiwer import process_words

def full_assessment(expected_text, asr_transcription, gentle_alignment):
    """
    Complete assessment combining jiwer + Gentle timing
    
    Args:
        audio_path: Audio file
        expected_text: Expected text
        asr_transcription: ASR output
        gentle_alignment: Gentle alignment results
    
    Returns:
        Complete assessment report
    """
    # 1. WER metrics using jiwer
    wer_output = process_words(expected_text, asr_transcription)
    
    # 2. Speaking rate from Gentle
    aligned_words = [w for w in gentle_alignment if w.get('timing')]
    if len(aligned_words) >= 2:
        duration = aligned_words[-1]['timing']['end'] - aligned_words[0]['timing']['start']
        wpm = len(aligned_words) / (duration / 60)
    else:
        wpm = None
    
    # 3. Combine results
    report = {
        # WER metrics
        'wer': wer_output.wer,
        'accuracy': 1 - wer_output.wer,
        'substitutions': wer_output.substitutions,
        'deletions': wer_output.deletions,
        'insertions': wer_output.insertions,
        'correct_words': wer_output.hits,
        
        # Fluency metrics
        'speaking_rate_wpm': wpm,
        'total_duration': duration if wpm else None,
        
        # Overall grade
        'overall_score': calculate_overall_grade(wer_output.wer, wpm),
    }
    
    return report


def calculate_overall_grade(wer, wpm):
    """Calculate overall grade from WER and speaking rate"""
    # Accuracy component (70% weight)
    accuracy = (1 - wer) * 0.7
    
    # Fluency component (30% weight)
    if wpm is None:
        fluency = 0
    elif wpm < 80:
        fluency = 0.5 * 0.3  # Too slow
    elif wpm > 200:
        fluency = 0.6 * 0.3  # Too fast
    elif 120 <= wpm <= 160:
        fluency = 1.0 * 0.3  # Ideal
    else:
        fluency = 0.8 * 0.3  # Acceptable
    
    overall = accuracy + fluency
    
    if overall >= 0.9:
        return 'A'
    elif overall >= 0.8:
        return 'B'
    elif overall >= 0.7:
        return 'C'
    elif overall >= 0.6:
        return 'D'
    else:
        return 'F'