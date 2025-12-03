from .hybrid_transcript import build_hybrid_transcript
from .gentle_aligner import align_with_gentle, parse_gentle_result


def combine_results(word_info, alignments):
    """
    Combine hybrid word info with Gentle alignments
    
    Args:
        word_info: List from build_hybrid_transcript
        alignments: List from parse_gentle_result
    
    Returns:
        Complete assessment for each word
    """
    results = []
    alignment_index = 0
    
    for info in word_info:
        result = {
            'expected': info['expected'],
            'actual': info['actual'],
            'similarity': info['similarity'],
            'status': info['status'],
            'timing': None,
            'phonemes': []
        }
        
        # If this word was included in alignment, get timing
        if info['include']:
            if alignment_index < len(alignments):
                align = alignments[alignment_index]
                
                if align['aligned']:
                    result['timing'] = {
                        'start': align['start'],
                        'end': align['end'],
                        'duration': align['duration']
                    }
                    result['phonemes'] = align['phonemes']
                
                alignment_index += 1
        
        results.append(result)
    
    return results


def assess_pronunciation(audio_path, expected_text, asr_transcription):
    """
    Complete pronunciation assessment
    
    Args:
        audio_path: Path to WAV audio file
        expected_text: What user should say
        asr_transcription: What your ASR heard
    
    Returns:
        Assessment results
    """
    
    print("Step 1: Building hybrid transcript...")
    print(f"Expected:  {expected_text}")
    print(f"ASR heard: {asr_transcription}")
    print()
    
    # Step 1: Build hybrid transcript
    hybrid = build_hybrid_transcript(expected_text, asr_transcription)
    transcript_for_gentle = hybrid['transcript']
    
    print(f"Sending to Gentle: '{transcript_for_gentle}'")
    print()
    
    # Step 2: Send to Gentle
    print("Step 2: Aligning with Gentle...")
    gentle_result = align_with_gentle(audio_path, transcript_for_gentle)
    
    # Step 3: Parse Gentle's result
    alignments = parse_gentle_result(gentle_result)
    
    print("Gentle alignment complete!")
    print()
    
    # Step 4: Combine everything
    print("Step 3: Combining results...")
    assessment = combine_results(hybrid['word_info'], alignments)
    
    return assessment




