import soundfile as sf
import os
from kokoro_tts import Kokoro
from config import config

# Initialize the Kokoro TTS engine
# Assuming Kokoro can initialize without explicit model paths and uses internal defaults or finds them
# based on the package installation. If this fails, we might need to specify model paths.
try:
    kokoro = Kokoro(config.MODEL_PATH, config.VOICES_PATH)
except Exception as e:
    print(f"Error initializing Kokoro TTS: {e}")
    print("Please ensure that espeak-ng is installed and discoverable by kokoro-tts.")
    print("On Windows, you might need to add it to your PATH environment variable.")
    exit(1)

# Text to be converted to speech
text_to_speak = "Hello. This is a test of Kokoro text-to-speech functionality and my developer name is nishchal naikwad."

# Get voice from config
voice = config.KOKORO_VOICE

# Generate audio samples
try:
    samples, sample_rate = kokoro.create(
        text_to_speak,
        voice=voice,
        speed=1.0, # default speed
        lang="en-us" # default language
    )

    # Ensure output directory exists
    output_dir = "output/audio"
    os.makedirs(output_dir, exist_ok=True)

    # Save the generated audio to a WAV file
    output_filename = os.path.join(output_dir, "test_audio.wav")
    sf.write(output_filename, samples, sample_rate)

    print(f"Successfully created {output_filename}")

except Exception as e:
    print(f"Error generating or saving audio: {e}")
    print("Please ensure that the specified voice is available and all dependencies are correctly installed.")
    exit(1)
