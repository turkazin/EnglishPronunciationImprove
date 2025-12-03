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
```

6. Create .\src\speakers\speaker_list\

 ```bash
mkdir .\src\speakers\speaker_list\
```
7. Move .onnx and .onnx.json files into .\src\speakers\speaker_list\

 ```bash
move *.onnx .\src\speakers\speaker_list\
```
 ```bash
move *.onnx.json .\src\speakers\speaker_list\
```

9. Start Docker and pull

```bash
docker pull lowerquality/gentle 
```

9. Start Gentle:
```bash
docker run -p 8765:8765 lowerquality/gentle
```




10. In another terminal, start backend (ensure you are in EnglishPronunciationImprove (main) folder and venv environment is activated):
```bash
cd backend
python app.py
```

11. In another terminal, start frontend (ensure you are in EnglishPronunciationImprove (main) folder and venv environment is activated):
```bash
cd frontend
python -m http.server 3000
```

12. Open: http://localhost:3000

## Technologies
- ASR: Wav2Vec2
- Alignment: Gentle
- TTS: Piper
- WER: jiwer
- Frontend: HTML/CSS/JS
- Backend: Flask + Uvicorn
