import torch
from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
import librosa


def load_asr_model(device="cpu"):
    processor = Wav2Vec2Processor.from_pretrained(
    "jonatasgrosman/wav2vec2-large-xlsr-53-english"
    )
    model = Wav2Vec2ForCTC.from_pretrained(
    "jonatasgrosman/wav2vec2-large-xlsr-53-english"
    ).to(device)

    return processor, model


def transcribe(processor, model, audio_file, device="cpu"):
    """
    audio — numpy array float32
    """

    audio, sr = librosa.load(audio_file, sr=16000)
    inputs = processor(
        audio,
        sampling_rate=16000,
        return_tensors="pt",
        padding=True
    ).input_values.to(device)

    with torch.no_grad():
        logits = model(inputs).logits

    ids = torch.argmax(logits, dim=-1)
    text = processor.batch_decode(ids)[0]

    return text.lower().strip()
