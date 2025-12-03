from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import json
from pathlib import Path
import sys
import string

# Add parent directory to path to import from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.app.asr_pipeline import load_asr_model, transcribe
from src.speakers.speaker_generate import PiperTTS, speaker_models_configs
from src.gentle_aligner.gentle_aligner import align_with_gentle, parse_gentle_result
from src.gentle_aligner.hybrid_transcript import build_hybrid_transcript
from src.gentle_aligner.assess_pronunciation import combine_results
from src.app.calculate_wer import full_assessment

from src.app.calculate_pronunciation import (
    calculate_speaking_rate,
    analyze_pauses,
    analyze_word_durations,
    calculate_fluency_score,
    calculate_overall_score
)

app = Flask(__name__)
CORS(app)

# Paths
BASE_DIR = Path(__file__).parent.parent
AUDIO_DIR = BASE_DIR / "audio"
TTS_TEMP_DIR = BASE_DIR / "src" / "speakers" / "temp_audio"
DATA_DIR = BASE_DIR / "data"

# Create directories
AUDIO_DIR.mkdir(exist_ok=True)
TTS_TEMP_DIR.mkdir(exist_ok=True)

# Load ASR model once at startup
print("Loading ASR model...")
asr_processor, asr_model = load_asr_model(device="cpu")
print("ASR model loaded!")

# Initialize TTS
print("Loading TTS model...")
tts_model_path, tts_config_path = speaker_models_configs['Lessac']  # Using Lessac speaker
tts = PiperTTS(tts_model_path, tts_config_path, device="cpu")
print("TTS model loaded!")



def remove_punctuation(text):
    """Remove punctuation from text, replace hyphens with spaces"""
    translator = str.maketrans("-", " ", ''.join(set(string.punctuation)-set('-')))
    return text.translate(translator)


# Store active sessions
sessions = {}


@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if server is running"""
    return jsonify({'status': 'ok', 'message': 'Server is running'})


@app.route('/api/session/start', methods=['POST'])
def start_session():
    """Start a new session"""
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        'files': [],  # Track files to cleanup
        'type': None  # 'words' or 'sentences'
    }
    return jsonify({'session_id': session_id})


@app.route('/api/session/end', methods=['POST'])
def end_session():
    """End session and cleanup temporary files"""
    data = request.json
    session_id = data.get('session_id')
    
    if session_id in sessions:
        # Cleanup files
        for file_path in sessions[session_id]['files']:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Error removing file {file_path}: {e}")
        
        # Remove session
        del sessions[session_id]
    
    # Also cleanup any orphaned files in temp directories
    cleanup_temp_files()
    
    return jsonify({'success': True})


def cleanup_temp_files():
    """Cleanup old temporary files"""
    # Clean TTS temp audio
    for file in TTS_TEMP_DIR.glob("*.wav"):
        try:
            os.remove(file)
        except:
            pass
    
    # Clean user audio recordings
    for file in AUDIO_DIR.glob("*.wav"):
        try:
            os.remove(file)
        except:
            pass


@app.route('/api/content/word', methods=['GET'])
def get_random_word():
    """Get a random word grouped by phoneme"""
    import random
    
    words_file = DATA_DIR / "words" / "words.json"
    
    with open(words_file, 'r') as f:
        words_data = json.load(f)
    
    # Choose random phoneme
    phoneme = random.choice(list(words_data.keys()))
    
    # Choose random word from that phoneme group
    word = random.choice(words_data[phoneme])
    
    return jsonify({
        'type': 'word',
        'phoneme': phoneme,
        'text': word
    })


@app.route('/api/content/sentence', methods=['GET'])
def get_random_sentence():
    """Get a random sentence"""
    import random
    
    sentences_file = DATA_DIR / "sentences" / "sentences.json"
    
    with open(sentences_file, 'r') as f:
        sentences_data = json.load(f)
    
    # Choose random sentence
    sentence_obj = random.choice(sentences_data)
    
    return jsonify({
        'type': 'sentence',
        'id': sentence_obj['id'],
        'text': sentence_obj['sentence'],
        'word_count': sentence_obj['word_count']
    })


@app.route('/api/tts/generate', methods=['POST'])
def generate_tts():
    """Generate TTS audio for given text"""
    data = request.json
    text = data.get('text', '')
    session_id = data.get('session_id')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    # Generate unique filename
    filename = f"tts_{uuid.uuid4()}.wav"
    output_path = TTS_TEMP_DIR / filename
    
    # Generate speech
    try:
        tts.generate_speech(text, str(output_path))
        
        # Track file for cleanup
        if session_id and session_id in sessions:
            sessions[session_id]['files'].append(str(output_path))
        
        return jsonify({
            'success': True,
            'audio_url': f'/api/audio/tts/{filename}'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/tts/<filename>', methods=['GET'])
def serve_tts_audio(filename):
    """Serve TTS audio file"""
    file_path = TTS_TEMP_DIR / filename
    
    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404
    
    return send_file(file_path, mimetype='audio/wav')


@app.route('/api/assessment/submit', methods=['POST'])
def submit_assessment():
    """Submit user recording for assessment"""
    try:
        # Get inputs
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file'}), 400
        
        audio_file = request.files['audio']
        expected_text = request.form.get('expected_text', '')
        session_id = request.form.get('session_id')
        
        if not expected_text:
            return jsonify({'error': 'No expected text'}), 400
        
        # CLEAN TEXT - Remove punctuation
        expected_text_clean = remove_punctuation(expected_text)
        
        # Save audio
        filename = f"recording_{uuid.uuid4()}.wav"
        audio_path = AUDIO_DIR / filename
        audio_file.save(audio_path)
        
        # Track file for cleanup
        if session_id and session_id in sessions:
            sessions[session_id]['files'].append(str(audio_path))
        
        print(f"\n{'='*70}")
        print(f"Processing: {expected_text}")
        print(f"Cleaned: {expected_text_clean}")
        print(f"{'='*70}")
        
        # Step 1: ASR Transcription
        print("\n[1/4] Running ASR...")
        asr_transcription = transcribe(asr_processor, asr_model, str(audio_path), device="cpu")
        asr_transcription_clean = remove_punctuation(asr_transcription)
        print(f"ASR Result: {asr_transcription}")
        print(f"ASR Cleaned: {asr_transcription_clean}")
        
        # Step 2: Build Hybrid Transcript (use cleaned versions)
        print("\n[2/4] Building hybrid transcript...")
        hybrid = build_hybrid_transcript(expected_text_clean, asr_transcription_clean, threshold=0.65)
        transcript_for_gentle = hybrid['transcript']
        print(f"Transcript for Gentle: {transcript_for_gentle}")
        
        # Step 3: Gentle Alignment
        print("\n[3/4] Aligning with Gentle...")
        try:
            gentle_result = align_with_gentle(str(audio_path), transcript_for_gentle)
            alignments = parse_gentle_result(gentle_result)
        except Exception as e:
            print(f"Gentle alignment error: {e}")
            alignments = []
        
        # Step 4: Combine Results
        print("\n[4/4] Combining results...")
        assessment = combine_results(hybrid['word_info'], alignments)
        
        # Calculate metrics using jiwer (with cleaned text)
        metrics = full_assessment(expected_text_clean, asr_transcription_clean, assessment)
        
        # Format assessment for frontend
        formatted_assessment = format_assessment_for_frontend(assessment, metrics)
        
        print("\n" + "="*70)
        print("Assessment Complete!")
        print("="*70 + "\n")
        
        return jsonify({
            'success': True,
            'assessment': formatted_assessment
        })
    
    except Exception as e:
        print(f"\nError in assessment: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

# def format_assessment_for_frontend(assessment, metrics):
#     """Format assessment data for frontend display"""
    
#     # Count statistics
#     total = len(assessment)
#     correct = sum(1 for a in assessment if a['status'] == 'correct')
#     mispronounced = sum(1 for a in assessment if a['status'] == 'mispronounced')
#     wrong = sum(1 for a in assessment if a['status'] == 'wrong_word')
#     skipped = sum(1 for a in assessment if a['status'] == 'skipped')
#     extra = sum(1 for a in assessment if a['status'] == 'extra')
    
#     # Calculate score
#     score_percentage = (correct / total * 100) if total > 0 else 0
    
#     # Format word details
#     word_details = []
#     for i, word in enumerate(assessment, 1):
#         detail = {
#             'index': i,
#             'expected': word['expected'],
#             'actual': word['actual'],
#             'status': word['status'],
#             'similarity': round(word['similarity'], 2),
#             'timing': None,
#             'phonemes': None
#         }
        
#         if word['timing']:
#             detail['timing'] = {
#                 'start': round(word['timing']['start'], 2),
#                 'end': round(word['timing']['end'], 2),
#                 'duration': round(word['timing']['duration'], 2)
#             }
        
#         if word['phonemes']:
#             phoneme_str = ' '.join([p['phoneme'] for p in word['phonemes']])
#             if phoneme_str != 'oov_S':
#                 detail['phonemes'] = phoneme_str
        
#         word_details.append(detail)
    
#     return {
#         'statistics': {
#             'total': total,
#             'correct': correct,
#             'mispronounced': mispronounced,
#             'wrong': wrong,
#             'skipped': skipped,
#             'extra': extra,
#             'score_percentage': round(score_percentage, 1)
#         },
#         'metrics': {
#             'wer': metrics.get('wer', 0),
#             'accuracy': metrics.get('accuracy', 0),
#             'overall_score': metrics.get('overall_score', 'N/A')
#         },
#         'word_details': word_details
#     }



def format_assessment_for_frontend(assessment, metrics):
    """Format assessment data for frontend display"""
    
    # Count statistics
    total = len(assessment)
    correct = sum(1 for a in assessment if a['status'] == 'correct')
    mispronounced = sum(1 for a in assessment if a['status'] == 'mispronounced')
    wrong = sum(1 for a in assessment if a['status'] == 'wrong_word')
    skipped = sum(1 for a in assessment if a['status'] == 'skipped')
    extra = sum(1 for a in assessment if a['status'] == 'extra')
    
    # Calculate score
    score_percentage = (correct / total * 100) if total > 0 else 0
    
    # Calculate pronunciation metrics
    speaking_rate = calculate_speaking_rate(assessment)
    pauses = analyze_pauses(assessment)
    duration_issues = analyze_word_durations(assessment)
    fluency = calculate_fluency_score(assessment)
    
    # Calculate overall score (combines accuracy, fluency, completion)
    overall = calculate_overall_score(assessment)
    
    # Format word details
    word_details = []
    for i, word in enumerate(assessment, 1):
        detail = {
            'index': i,
            'expected': word['expected'],
            'actual': word['actual'],
            'status': word['status'],
            'similarity': round(word['similarity'], 2),
            'timing': None,
            'phonemes': None
        }
        
        if word['timing']:
            detail['timing'] = {
                'start': round(word['timing']['start'], 2),
                'end': round(word['timing']['end'], 2),
                'duration': round(word['timing']['duration'], 2)
            }
        
        if word['phonemes']:
            phoneme_str = ' '.join([p['phoneme'] for p in word['phonemes']])
            if phoneme_str != 'oov_S':
                detail['phonemes'] = phoneme_str
        
        word_details.append(detail)
    
    return {
        'statistics': {
            'total': total,
            'correct': correct,
            'mispronounced': mispronounced,
            'wrong': wrong,
            'skipped': skipped,
            'extra': extra,
            'score_percentage': round(score_percentage, 1)
        },
        'metrics': {
            'wer': round(metrics.get('wer', 0) * 100, 1),
            'accuracy': round(metrics.get('accuracy', 0) * 100, 1),
            'speaking_rate_wpm': round(speaking_rate['wpm'], 0) if speaking_rate else None,
            'speaking_rate_rating': speaking_rate['rating'] if speaking_rate else None,
            'fluency_score': fluency['score'] if fluency else None,
            'fluency_grade': fluency['grade'] if fluency else None,
            'overall_score': round(overall['overall_score'] * 100, 1) if overall else None,
            'overall_percentage': round(overall['percentage'], 1) if overall else None,
            'overall_grade': overall['grade'] if overall else None
        },
        'analysis': {
            'pauses': len(pauses),
            'long_pauses': len([p for p in pauses if p['severity'] == 'long']),
            'duration_issues': len(duration_issues),
            'stretched_words': len([d for d in duration_issues if d['issue'] == 'stretched']),
            'rushed_words': len([d for d in duration_issues if d['issue'] == 'rushed'])
        },
        'word_details': word_details
    }






if __name__ == '__main__':
    import uvicorn
    
    # Wrap Flask app for ASGI
    from asgiref.wsgi import WsgiToAsgi
    asgi_app = WsgiToAsgi(app)
    
    print("\n" + "="*70)
    print("Starting Pronunciation Assessment Server")
    print("="*70)
    print("\nMake sure Gentle is running:")
    print("  docker run -p 8765:8765 lowerquality/gentle")
    print("\nServer will start at: http://localhost:8000")
    print("="*70 + "\n")
    
    uvicorn.run(asgi_app, host="0.0.0.0", port=8000, log_level="info")