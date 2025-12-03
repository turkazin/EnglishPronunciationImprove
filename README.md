# EnglishPronunciationImprove

## Make sure you have
- Python ~3.11
- Docker


### Quick start
1. Clone the repository
```bash
git clone https://github.com/turkazin/EnglishPronunciationImprove.git
```


2. Move into repository
```bash
cd EnglishPronunciationImprove
```

3. Create and then activate venv

```bash
python -m venv venv
```
```bash
.\venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Install models for TTS
```bash
python -m piper.download_voices en_US-lessac-medium
python -m piper.download_voices en_US-ryan-high
python -m piper.download_voices en_US-ljspeech-high
python -m piper.download_voices en_GB-cori-high
```

6. Move .onnx and .onnx.json files into .\src\speakers\speaker_list
```bash
move *onnx* .\src\speakers\speaker_list
```
```bash
mv *onnx* .\src\speakers\speaker_list # if linux like
```

7. Start Docker and pull

```bash
docker pull lowerquality/gentle 
```

8. Start Gentle:
```bash
docker run -p 8765:8765 lowerquality/gentle
```

9. Start backend:
```bash
cd backend
python app.py
```

10. Start frontend:
```bash
cd frontend
python -m http.server 3000
```

11. Open: http://localhost:3000

## Technologies
- ASR: Wav2Vec2
- Alignment: Gentle
- TTS: Piper
- WER: jiwer
- Frontend: HTML/CSS/JS
- Backend: Flask + Uvicorn
