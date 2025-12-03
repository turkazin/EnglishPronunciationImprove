# EnglishPronunciationImprove

## Make sure you have
- Python ~3.11
- Docker


### Quick start
. Clone the repository
```bash
git clone https://github.com/turkazin/EnglishPronunciationImprove.git
```


. Move into repository
```bash
cd EnglishPronunciationImprove
```

. Create and then activate venv

```bash
python -m venv venv
```
```bash
./venv/Scripts/activate
```

. Install dependencies:
```bash
pip install -r requirements.txt
```

. Install models for TTS
```bash
python -m piper.download_voices en_US-lessac-medium
python -m piper.download_voices en_US-ryan-high
python -m piper.download_voices en_US-ljspeech-high
python -m piper.download_voices en_GB-cori-high
```

. Move .onnx and .onnx.json files into ./src/speakers/speaker_list
```bash
mv *onnx* ./src/speakers/speaker_list
```

. Start Docker and pull

```bash
docker pull lowerquality/gentle 
```

. Start Gentle:
```bash
docker run -p 8765:8765 lowerquality/gentle
```

. Start backend:
```bash
cd backend
python app.py
```

. Start frontend:
```bash
cd frontend
python -m http.server 3000
```

. Open: http://localhost:3000

## Technologies
- ASR: Wav2Vec2
- Alignment: Gentle
- TTS: Piper
- WER: jiwer
- Frontend: HTML/CSS/JS
- Backend: Flask + Uvicorn
