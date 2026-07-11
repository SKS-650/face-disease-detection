import os
import whisper
import torch

# Initialize a global variable for lazy loading
_whisper_model = None

def get_whisper_model(model_name: str = "base"):
    """
    Lazy loads the Whisper model to save memory until it is explicitly needed.
    """
    global _whisper_model
    if _whisper_model is None:
        # Automatically selects GPU if available, else CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _whisper_model = whisper.load_model(model_name, device=device)
    return _whisper_model

def transcribe_audio_whisper(audio_path: str, model_name: str = "base") -> str:
    """
    Transcribes an audio file into text using OpenAI's Whisper model.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found at: {audio_path}")
        
    try:
        model = get_whisper_model(model_name)
        result = model.transcribe(audio_path)
        return result.get("text", "").strip()
    except Exception as e:
        # Replace with your custom project logger if required
        print(f"Error during Whisper transcription: {str(e)}")
        raise e