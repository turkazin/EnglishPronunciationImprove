def analyze_pauses(alignment):
    """Find long pauses between words"""
    pauses = []
    
    for i in range(len(alignment) - 1):
        current = alignment[i]
        next_word = alignment[i + 1]
        
        if current.get('timing') and next_word.get('timing'):
            pause_duration = next_word['timing']['start'] - current['timing']['end']
            
            if pause_duration > 0.42:  # Longer than 420ms
                pauses.append({
                    'after': current['expected'],
                    'before': next_word['expected'],
                    'duration': pause_duration,
                    'severity': 'long' if pause_duration > 1.0 else 'medium'
                })
    
    return pauses



def calculate_speaking_rate(alignment):
    """Calculate words per minute"""
    # Get first and last word timing
    aligned_words = [w for w in alignment if w.get('timing')]
    
    if len(aligned_words) < 2:
        return None
    
    start = aligned_words[0]['timing']['start']
    end = aligned_words[-1]['timing']['end']
    
    duration_seconds = end - start
    duration_minutes = duration_seconds / 60
    
    word_count = len(aligned_words)
    wpm = word_count / duration_minutes
    
    return {
        'wpm': wpm,
        'duration': duration_seconds,
        'word_count': word_count,
        'rating': 'slow' if wpm < 100 else 'normal' if wpm < 160 else 'fast'
    }


def calculate_completion_rate(assessment):
    """Calculate what percentage was read"""
    total_words = len([w for w in assessment if w['expected'] != '[none]'])
    skipped_words = len([w for w in assessment if w['status'] == 'skipped'])
    wrong_words = len([w for w in assessment if w['status'] == 'wrong_word'])
    
    read_words = total_words - skipped_words
    completion_rate = read_words / total_words if total_words > 0 else 0
    
    return {
        'total': total_words,
        'read': read_words,
        'skipped': skipped_words,
        'wrong': wrong_words,
        'rate': completion_rate
    }



def analyze_word_durations(alignment):
    """Check if words are too long or too short"""
    issues = []
    
    for word in alignment:
        if not word.get('timing'):
            continue
        
        word_text = word['expected']
        duration = word['timing']['duration']
        
        # Rough estimate: 0.08s per letter
        expected_duration = len(word_text) * 0.08
        
        ratio = duration / expected_duration
        
        if ratio > 1.8:
            issues.append({
                'word': word_text,
                'issue': 'stretched',
                'duration': duration,
                'expected': expected_duration,
                'ratio': ratio
            })
        elif ratio < 0.5:
            issues.append({
                'word': word_text,
                'issue': 'rushed',
                'duration': duration,
                'expected': expected_duration,
                'ratio': ratio
            })
    
    return issues



def calculate_fluency_score(alignment):
    """Calculate fluency based on pauses and rate"""
    rate = calculate_speaking_rate(alignment)
    pauses = analyze_pauses(alignment)
    
    if not rate:
        return None
    
    # Score components
    score = 100
    
    # Penalize for slow/fast speech
    if rate['wpm'] < 80:
        score -= 30
    elif rate['wpm'] < 100:
        score -= 15
    elif rate['wpm'] > 200:
        score -= 20
    
    # Penalize for pauses
    long_pauses = [p for p in pauses if p['severity'] == 'long']
    medium_pauses = [p for p in pauses if p['severity'] == 'medium']
    
    score -= len(long_pauses) * 10
    score -= len(medium_pauses) * 5
    
    score = max(0, min(100, score))
    
    return {
        'score': score,
        'grade': 'A' if score >= 90 else 'B' if score >= 80 else 'C' if score >= 70 else 'D' if score >= 60 else 'F'
    }



def calculate_accuracy_score(assessment):
    """Calculate pronunciation accuracy"""
    total = len([w for w in assessment if w['expected'] != '[none]'])
    correct = len([w for w in assessment if w['status'] == 'correct'])
    
    accuracy = correct / total if total > 0 else 0
    
    return {
        'accuracy': accuracy,
        'correct': correct,
        'total': total
    }


def calculate_overall_score(assessment):
    """Combine all metrics into overall score"""
    accuracy = calculate_accuracy_score(assessment)
    fluency = calculate_fluency_score(assessment)
    completion = calculate_completion_rate(assessment)
    
    # Handle None values safely
    if accuracy is None or completion is None:
        return None
    
    # If fluency calculation failed, give it a default score
    if fluency is None:
        fluency_normalized = 0.5  # Default to 50% if can't calculate
    else:
        fluency_normalized = fluency['score'] / 100
    
    # Weighted average
    overall = (
        accuracy['accuracy'] * 0.5 +      # 50% weight on accuracy
        fluency_normalized * 0.3 +        # 30% weight on fluency
        completion['rate'] * 0.2           # 20% weight on completion
    )
    
    return {
        'overall_score': overall,
        'percentage': overall * 100,
        'grade': 'A' if overall >= 0.9 else 'B' if overall >= 0.8 else 'C' if overall >= 0.7 else 'D' if overall >= 0.6 else 'F',
        'components': {
            'accuracy': accuracy['accuracy'],
            'fluency': fluency_normalized,
            'completion': completion['rate']
        }
    }


