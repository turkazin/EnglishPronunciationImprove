# src/speakers/speaker_generate.py

import os
import wave
from piper import PiperVoice

current_dir = os.path.dirname(os.path.abspath(__file__))
speaker_dir = os.path.join(current_dir, "speaker_list")

speaker_models_configs = {}

for file in os.listdir(speaker_dir):
    if file.endswith(".onnx") and not file.endswith(".onnx.json"):
        model_path = os.path.join(speaker_dir, file)
        config_path = model_path + ".json"  # автоматически ищем рядом .json
        
        if os.path.exists(config_path):
            # Из имени файла делаем красивое имя спикера
            name = file.replace("en_US-", "").replace("-medium", "").replace("-high", "").replace(".onnx", "")
            name = name.capitalize()
            if "lessac" in name.lower():
                name = "Lessac"
            elif "ryan" in name.lower():
                name = "Ryan"
            elif "cori" in name.lower():
                name = "Cori"
            elif "ljspeech" in name.lower():
                name = "Ljspeech"
                
            speaker_models_configs[name] = (model_path, config_path)
            print(f"Loaded speaker: {name}")

if not speaker_models_configs:
    print("No Piper models found in src/speakers/speaker_list/")
    print("Download from: https://github.com/rhasspy/piper-voices")
else:
    print(f"Available speakers: {list(speaker_models_configs.keys())}")


class PiperTTS:
    def __init__(self, model_path: str, config_path: str = None, device="cpu"):
        print(f"Loading Piper model: {model_path}")
        self.voice = PiperVoice.load(model_path, config_path=config_path)

    def generate_speech(self, text: str, output_path: str, config=None):
        with wave.open(output_path, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file, syn_config=config)
