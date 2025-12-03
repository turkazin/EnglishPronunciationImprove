import requests



def align_with_gentle(audio_path, transcript, gentle_url="http://localhost:8765"):
    """
    Send audio and transcript to Gentle for forced alignment
    
    Args:
        audio_path: Path to WAV audio file
        transcript: Text transcript (the corrected one from hybrid_transcript)
        gentle_url: URL where Gentle is running (default: http://localhost:8765)
    
    Returns:
        Dictionary with alignment results
    """
    url = f"{gentle_url}/transcriptions"
    
    # Open audio file
    with open(audio_path, 'rb') as audio_file:
        # Prepare request
        files = {'audio': audio_file}
        data = {'transcript': transcript}
        params = {'async': 'false'}  # Wait for result
        
        # Send request
        response = requests.post(
            url,
            params=params,
            files=files,
            data=data,
            timeout=60  # 60 seconds timeout
        )
    
    # Check if successful
    if response.status_code != 200:
        raise Exception(f"Gentle failed: {response.text}")
    
    # Return JSON result
    return response.json()


def parse_gentle_result(gentle_result):
    """
    Parse Gentle's result into simple format
    
    Args:
        gentle_result: JSON response from Gentle
    
    Returns:
        List of word alignments
    """
    words = []
    
    for word_data in gentle_result.get('words', []):
        word = word_data.get('word', '')
        
        if word_data.get('case') == 'success':
            # Word was successfully aligned
            words.append({
                'word': word,
                'start': word_data.get('start'),
                'end': word_data.get('end'),
                'duration': word_data.get('end') - word_data.get('start'),
                'aligned': True,
                'phonemes': [
                    {
                        'phoneme': p.get('phone', ''),
                        'duration': p.get('duration', 0.0)
                    }
                    for p in word_data.get('phones', [])
                ]
            })
        else:
            # Word failed to align
            words.append({
                'word': word,
                'start': None,
                'end': None,
                'duration': None,
                'aligned': False,
                'phonemes': []
            })
    
    return words