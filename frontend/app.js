const API_URL = 'http://localhost:8000/api';

let currentSessionId = null;
let currentContentType = null;
let currentContent = null;
let mediaRecorder = null;
let audioChunks = [];
let audioBlob = null;

// Navigation
function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    document.getElementById(screenId).classList.add('active');
}

// Start Session
async function startSession(type) {
    try {
        // Create new session
        const response = await fetch(`${API_URL}/session/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        currentSessionId = data.session_id;
        currentContentType = type;
        
        // Load content
        await loadNewContent();
        
        // Show practice screen
        showScreen('practiceScreen');
        document.getElementById('practiceTitle').textContent = 
            type === 'word' ? 'Practice Words' : 'Practice Sentences';
        
    } catch (error) {
        alert('Error starting session: ' + error.message);
    }
}

// Load New Content
async function loadNewContent() {
    try {
        const endpoint = currentContentType === 'word' ? '/content/word' : '/content/sentence';
        const response = await fetch(`${API_URL}${endpoint}`);
        const data = await response.json();
        
        currentContent = data;
        
        // Display content
        document.getElementById('contentText').textContent = data.text;
        
        if (data.type === 'word') {
            document.getElementById('contentInfo').textContent = `Phoneme: /${data.phoneme}/`;
        } else {
            document.getElementById('contentInfo').textContent = `${data.word_count} words`;
        }
        
        // Reset UI
        resetPracticeUI();
        
    } catch (error) {
        alert('Error loading content: ' + error.message);
    }
}

function resetPracticeUI() {
    document.getElementById('ttsBtn').disabled = false;
    document.getElementById('ttsStatus').textContent = '';
    document.getElementById('ttsAudio').style.display = 'none';
    
    document.getElementById('recordBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
    document.getElementById('submitBtn').disabled = true;
    document.getElementById('recordingStatus').textContent = '';
    document.getElementById('audioPlayback').style.display = 'none';
    document.getElementById('loadingStatus').textContent = '';
    
    audioBlob = null;
}

// TTS
async function playTTS() {
    try {
        document.getElementById('ttsBtn').disabled = true;
        document.getElementById('ttsStatus').textContent = '⏳ Generating audio...';
        
        const response = await fetch(`${API_URL}/tts/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: currentContent.text,
                session_id: currentSessionId
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const audioElement = document.getElementById('ttsAudio');
            audioElement.src = `${API_URL.replace('/api', '')}${data.audio_url}`;
            audioElement.style.display = 'block';
            audioElement.play();
            
            document.getElementById('ttsStatus').textContent = '✅ Audio ready! Click play button above.';
        } else {
            throw new Error(data.error);
        }
        
    } catch (error) {
        document.getElementById('ttsStatus').textContent = '❌ Error generating audio';
        alert('TTS Error: ' + error.message);
    } finally {
        document.getElementById('ttsBtn').disabled = false;
    }
}

// Recording
async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = () => {
            audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            const audioUrl = URL.createObjectURL(audioBlob);
            
            const playback = document.getElementById('audioPlayback');
            playback.src = audioUrl;
            playback.style.display = 'block';
            
            document.getElementById('submitBtn').disabled = false;
            document.getElementById('recordingStatus').textContent = 
                '✅ Recording saved! You can play it back or submit for assessment.';
        };
        
        mediaRecorder.start();
        
        document.getElementById('recordBtn').disabled = true;
        document.getElementById('stopBtn').disabled = false;
        document.getElementById('recordingStatus').textContent = '🔴 Recording...';
        
    } catch (error) {
        alert('Error accessing microphone: ' + error.message);
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
        
        document.getElementById('recordBtn').disabled = false;
        document.getElementById('stopBtn').disabled = true;
    }
}

// Submit Assessment
async function submitAssessment() {
    if (!audioBlob) {
        alert('Please record audio first');
        return;
    }
    
    try {
        document.getElementById('submitBtn').disabled = true;
        document.getElementById('loadingStatus').textContent = 
            '⏳ Analyzing pronunciation... This may take 10-20 seconds.';
        
        // Prepare form data
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.wav');
        formData.append('expected_text', currentContent.text);
        formData.append('session_id', currentSessionId);
        
        // Submit
        const response = await fetch(`${API_URL}/assessment/submit`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResults(data.assessment);
            showScreen('resultsScreen');
        } else {
            throw new Error(data.error);
        }
        
    } catch (error) {
        alert('Assessment Error: ' + error.message);
    } finally {
        document.getElementById('submitBtn').disabled = false;
        document.getElementById('loadingStatus').textContent = '';
    }
}

// Display Results
// function displayResults(assessment) {
//     const stats = assessment.statistics;
//     const metrics = assessment.metrics;
//     const wordDetails = assessment.word_details;
    
//     // Score
//     document.getElementById('scoreValue').textContent = `${stats.score_percentage}%`;
//     document.getElementById('correctWords').textContent = stats.correct;
//     document.getElementById('totalWords').textContent = stats.total;
    
//     // Statistics
//     document.getElementById('statCorrect').textContent = stats.correct;
//     document.getElementById('statMispronounced').textContent = stats.mispronounced;
//     document.getElementById('statWrong').textContent = stats.wrong;
//     document.getElementById('statSkipped').textContent = stats.skipped;
    
//     // Word Details
//     const wordDetailsList = document.getElementById('wordDetailsList');
//     wordDetailsList.innerHTML = '';
    
//     wordDetails.forEach(word => {
//         const wordDiv = document.createElement('div');
//         wordDiv.className = `word-detail-item status-${word.status}`;
        
//         const statusSymbol = {
//             'correct': '✓',
//             'mispronounced': '⚠',
//             'wrong_word': '✗',
//             'skipped': '-',
//             'extra': '+'
//         }[word.status] || '?';
        
//         const statusText = {
//             'correct': 'Correct',
//             'mispronounced': 'Mispronounced',
//             'wrong_word': 'Wrong Word',
//             'skipped': 'Skipped',
//             'extra': 'Extra'
//         }[word.status] || word.status;
        
//         let headerHTML = `
//             <div class="word-detail-header">
//                 <div class="word-detail-text">
//                     ${statusSymbol} ${word.expected}
//                     ${word.actual !== word.expected ? ` → <em>${word.actual}</em>` : ''}
//                 </div>
//                 <div class="word-detail-status">${statusText}</div>
//             </div>
//         `;
        
//         let infoHTML = '<div class="word-detail-info">';
//         infoHTML += `Similarity: ${(word.similarity * 100).toFixed(0)}%`;
        
//         if (word.timing) {
//             infoHTML += `<br>Timing: ${word.timing.start}s - ${word.timing.end}s (${word.timing.duration}s)`;
//         }
        
//         if (word.phonemes) {
//             infoHTML += `<br>Phonemes: ${word.phonemes}`;
//         }
        
//         infoHTML += '</div>';
        
//         wordDiv.innerHTML = headerHTML + infoHTML;
//         wordDetailsList.appendChild(wordDiv);
//     });
    
//     // Scroll to top
//     window.scrollTo({ top: 0, behavior: 'smooth' });
// }

function displayResults(assessment) {
    const stats = assessment.statistics;
    const metrics = assessment.metrics;
    const analysis = assessment.analysis;
    const wordDetails = assessment.word_details;
    
    // Score
    document.getElementById('scoreValue').textContent = `${stats.score_percentage}%`;
    document.getElementById('correctWords').textContent = stats.correct;
    document.getElementById('totalWords').textContent = stats.total;
    
    // Statistics
    document.getElementById('statCorrect').textContent = stats.correct;
    document.getElementById('statMispronounced').textContent = stats.mispronounced;
    document.getElementById('statWrong').textContent = stats.wrong;
    document.getElementById('statSkipped').textContent = stats.skipped;
    
    // NEW: Detailed Metrics
    document.getElementById('metricWER').textContent = `${metrics.wer}%`;
    document.getElementById('metricAccuracy').textContent = `${metrics.accuracy}%`;
    document.getElementById('metricWPM').textContent = 
        metrics.speaking_rate_wpm ? `${metrics.speaking_rate_wpm} WPM (${metrics.speaking_rate_rating})` : 'N/A';
    document.getElementById('metricFluency').textContent = 
        metrics.fluency_score ? `${metrics.fluency_score}/100 (${metrics.fluency_grade})` : 'N/A';
    document.getElementById('metricGrade').textContent = 
        metrics.overall_grade || 'N/A';
    
    // NEW: Fluency Analysis
    if (analysis.pauses > 0 || analysis.duration_issues > 0) {
        document.getElementById('fluencyAnalysis').style.display = 'block';
        document.getElementById('longPauses').textContent = analysis.long_pauses;
        document.getElementById('stretchedWords').textContent = analysis.stretched_words;
        document.getElementById('rushedWords').textContent = analysis.rushed_words;
    }
    
    // Word Details (same as before)
    const wordDetailsList = document.getElementById('wordDetailsList');
    wordDetailsList.innerHTML = '';
    
    wordDetails.forEach(word => {
        const wordDiv = document.createElement('div');
        wordDiv.className = `word-detail-item status-${word.status}`;
        
        const statusSymbol = {
            'correct': '✓',
            'mispronounced': '⚠',
            'wrong_word': '✗',
            'skipped': '-',
            'extra': '+'
        }[word.status] || '?';
        
        const statusText = {
            'correct': 'Correct',
            'mispronounced': 'Mispronounced',
            'wrong_word': 'Wrong Word',
            'skipped': 'Skipped',
            'extra': 'Extra'
        }[word.status] || word.status;
        
        let headerHTML = `
            <div class="word-detail-header">
                <div class="word-detail-text">
                    ${statusSymbol} ${word.expected}
                    ${word.actual !== word.expected ? ` → <em>${word.actual}</em>` : ''}
                </div>
                <div class="word-detail-status">${statusText}</div>
            </div>
        `;
        
        let infoHTML = '<div class="word-detail-info">';
        infoHTML += `Similarity: ${(word.similarity * 100).toFixed(0)}%`;
        
        if (word.timing) {
            infoHTML += `<br>Timing: ${word.timing.start}s - ${word.timing.end}s (${word.timing.duration}s)`;
        }
        
        if (word.phonemes) {
            infoHTML += `<br>Phonemes: ${word.phonemes}`;
        }
        
        infoHTML += '</div>';
        
        wordDiv.innerHTML = headerHTML + infoHTML;
        wordDetailsList.appendChild(wordDiv);
    });
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}









// Try Again
function tryAgain() {
    showScreen('practiceScreen');
    resetPracticeUI();
}

// Next Content
async function nextContent() {
    showScreen('practiceScreen');
    await loadNewContent();
}

// End Session
async function endSession() {
    if (!confirm('Are you sure you want to end the session?')) {
        return;
    }
    
    try {
        if (currentSessionId) {
            await fetch(`${API_URL}/session/end`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: currentSessionId })
            });
        }
        
        // Reset
        currentSessionId = null;
        currentContentType = null;
        currentContent = null;
        audioBlob = null;
        
        // Go to start screen
        showScreen('startScreen');
        
    } catch (error) {
        console.error('Error ending session:', error);
        showScreen('startScreen');
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Pronunciation Assessment App Loaded');
});