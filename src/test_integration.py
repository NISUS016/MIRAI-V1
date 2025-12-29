import time
import pygame
import threading
import queue
import os
from src import lm_studio_handler
from src import tts_handler

# Global queue for audio file paths
audio_queue = queue.Queue()

def audio_worker():
    """Background worker that plays audio files sequentially."""
    pygame.mixer.init()
    while True:
        file_path = audio_queue.get()
        if file_path is None: break
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.05)
            pygame.mixer.music.unload()
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error playing {file_path}: {e}")
        finally:
            audio_queue.task_done()
    pygame.mixer.quit()

def run_integration_test():
    """
    Runs an integration test to measure "Time to First Audio" (TTFA)
    and demonstrates a gapless threaded audio queue.
    """
    print("--- Starting Threaded Queue Integration Test ---")

    test_prompt = "Hey Mirai, tell me a medium-length story about a brave robot who wanted to see the ocean."
    print(f"Test Prompt: '{test_prompt}'\n")

    # Start the background audio worker
    worker_thread = threading.Thread(target=audio_worker, daemon=True)
    worker_thread.start()

    # --- Start Measurement ---
    start_time = time.time()

    # 1. Get the response generator from the LLM handler
    print("Requesting streaming response from LLM...")
    llm_generator = lm_studio_handler.get_llm_response(test_prompt)
    
    first_sentence_detected = False

    # 2. Iterate over yielded sentences
    for sentence in llm_generator:
        if "error" in sentence.lower():
            print(f"Test Failed: {sentence}")
            audio_queue.put(None)
            return

        if not first_sentence_detected:
            # First sentence yielded
            print(f"First sentence yielded: '{sentence}'")
            first_sentence_detected = True
            
            # 3. Generate and queue the first sentence immediately
            first_audio_data = tts_handler.generate_speech(sentence)
            if first_audio_data:
                audio_queue.put(first_audio_data["file_path"])
                # 4. Measure and print TTFA
                ttfa = time.time() - start_time
                print(f"\n--- Time to First Audio (TTFA): {ttfa:.2f} seconds ---\n")
        else:
            # Generate and queue subsequent sentences
            audio_data = tts_handler.generate_speech(sentence)
            if audio_data:
                audio_queue.put(audio_data["file_path"])

    # Wait for all audio to finish playing
    print("Waiting for audio playback to complete...")
    audio_queue.join()
    audio_queue.put(None)
    worker_thread.join()

    print("\n--- Threaded Queue Integration Test Complete ---")


if __name__ == "__main__":
    run_integration_test()