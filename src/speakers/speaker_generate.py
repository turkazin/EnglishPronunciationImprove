import wave

from piper import PiperVoice, SynthesisConfig

import os

path = os.path.dirname(os.path.abspath(__file__)) + '\\speaker_list\\'
paths = os.listdir(path)
models = [path+i for i in paths if i[-1] == 'x']
configs = [path+i for i in paths if i[-1] == 'n']
ik = list(zip(models, configs))
speaker_list = ['Cori', 'Lessac', 'Ljspeech', 'Ryan']
speaker_models_configs = {i:j for i, j in zip(speaker_list, ik)}



class PiperTTS:
    def __init__(self, model_path: str, config_path: str = None, device="cpu"):

        self.device = device
        self.voice = PiperVoice.load(model_path, config_path=config_path)


    def generate_speech(self, text: str,  
                        output_path: str,
                       config: SynthesisConfig = None):

        with wave.open(output_path, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file, syn_config=config)



if __name__ == "__main__":
    print(path)
    print(paths)
    print(models)
    print(configs)
    print(speaker_models_configs)