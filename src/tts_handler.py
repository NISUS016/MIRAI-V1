# src/tts_handler.py

import os
import soundfile as sf
import re # Import the re module for regular expressions
from kokoro_tts import Kokoro
from config import config
import uuid # Added for unique filenames

# --- Module-level TTS Engine Initialization ---
try:
    # Initialize the Kokoro engine once when the module is loaded.
    # This is more efficient than re-initializing for every function call.
    print("Initializing Kokoro TTS engine...")
    kokoro_engine = Kokoro(config.MODEL_PATH, config.VOICES_PATH)
    
    # --- WARM UP ---
    # Trigger a small synthesis to "warm up" the ONNX runtime and CPU cache.
    # This significantly reduces the latency of the first real request.
    print("Warming up Kokoro TTS engine...")
    kokoro_engine.create("Warm up.", voice=config.KOKORO_VOICE, lang="en-us")
    
    print("Kokoro TTS engine initialized and warmed up successfully.")
    _engine_initialized = True
except Exception as e:
    print(f"FATAL: Failed to initialize Kokoro TTS engine: {e}")
    print("Please ensure model files are correct and all dependencies (like espeak-ng) are installed.")
    kokoro_engine = None
    _engine_initialized = False

def clean_text_for_tts(text: str) -> str:
    """
    Cleans the input text for optimal Text-to-Speech synthesis.
    Removes Markdown-specific characters and normalizes newlines.
    """
    # Remove common Markdown symbols: *, #, _, >
    text = re.sub(r'[\*#_>]', '', text)
    # Remove emojis (non-ASCII characters)
    text = re.sub(r'[^\x00-\x7F]+', '', text)
    # Replace multiple newlines with a single space
    text = re.sub(r'\n+', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def generate_speech(text: str, output_filename: str = None, speed: float = 1.0) -> dict | None:
    """
    Synthesizes speech from text using the pre-initialized Kokoro engine.

    Args:
        text: The text to be converted to speech.
        output_filename: The desired filename for the output audio. If None, a unique one is generated.
        speed: The playback speed (default 1.0).

    Returns:
        A dictionary containing the 'file_path' and 'duration' of the
        generated audio, or None if an error occurred.
    """
    if not _engine_initialized:
        print("Error: TTS engine is not initialized. Cannot generate speech.")
        return None

    # Define the output path, ensuring the directory exists.
    output_dir = "output/audio"
    os.makedirs(output_dir, exist_ok=True)
    
    if output_filename is None:
        output_filename = f"speech_{uuid.uuid4().hex[:8]}.wav"
        
    output_path = os.path.join(output_dir, output_filename)

    # Clean the text before passing it to the TTS engine
    cleaned_text = clean_text_for_tts(text)

    print(f"Generating speech for text: '{cleaned_text[:50]}...' with speed {speed}")

    try:
        # Synthesize the text using the configured voice and requested speed
        samples, sample_rate = kokoro_engine.create(
            cleaned_text, # Use the cleaned text here
            voice=config.KOKORO_VOICE,
            speed=speed,
            lang="en-us"
        )

        # Save the output to the specified file
        sf.write(output_path, samples, sample_rate)
        print(f"Speech saved to: {output_path}")

        # Calculate the duration of the audio
        duration_seconds = len(samples) / sample_rate

        return {
            "file_path": output_path,
            "duration": duration_seconds
        }

    except Exception as e:
        print(f"Error during speech generation or saving: {e}")
        return None

if __name__ == '__main__':
    print("\n--- Testing TTS Handler with Speed ---")
    result = generate_speech("Testing variable playback speed.", speed=1.2)
    if result:
        print(f"Test successful! Path: {result['file_path']}, Duration: {result['duration']:.2f}s")