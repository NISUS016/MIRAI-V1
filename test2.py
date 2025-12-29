import os
import time
import numpy as np
import soundfile as sf

# FORCE CPU: This ensures the 4050's VRAM is kept free for your LLM and Pygame
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

try:
    from kokoro_tts import Kokoro
    from config import config
except ImportError:
    print("Error: Ensure you are running this from the project root or have your PYTHONPATH set.")
    exit(1)

def run_benchmark():
    # 1. Initialization Timing
    print("--- Phase 1: Model Loading ---")
    init_start = time.perf_counter()
    try:
        # Assuming your config has MODEL_PATH and VOICES_PATH defined
        kokoro = Kokoro(config.MODEL_PATH, config.VOICES_PATH)
        init_end = time.perf_counter()
        print(f"Model loaded in: {init_end - init_start:.4f}s")
    except Exception as e:
        print(f"Initialization failed: {e}")
        return

    # 2. Latency Test Case
    test_text = "Hello. This is a latency test for my AI avatar system. I need to be fast."
    voice = config.KOKORO_VOICE # "af_heart"
    
    print(f"\n--- Phase 2: Synthesis Latency (Text: {len(test_text)} chars) ---")
    
    # We run it once to "warm up" the CPU cache
    kokoro.create(test_text, voice=voice)
    
    # Actual timed run
    start_time = time.perf_counter()
    
    samples, sample_rate = kokoro.create(
        test_text,
        voice=voice,
        speed=1.0,
        lang="en-us"
    )
    
    end_time = time.perf_counter()
    
    # 3. Metrics Calculation
    total_latency_ms = (end_time - start_time) * 1000
    audio_duration_sec = len(samples) / sample_rate
    rtf = (end_time - start_time) / audio_duration_sec # Real-Time Factor
    
    print(f"Total Inference Time: {total_latency_ms:.2f} ms")
    print(f"Audio Duration:      {audio_duration_sec:.2f} seconds")
    print(f"Real-Time Factor:    {rtf:.4f} (Values < 1.0 mean faster than real-time)")
    
    # Target Check
    if total_latency_ms < 500:
        print("✅ PERFORMANCE: Excellent (Under 500ms target)")
    elif total_latency_ms < 1000:
        print("⚠️ PERFORMANCE: Good (Under 1s, but over 500ms target)")
    else:
        print("❌ PERFORMANCE: Sluggish (Over 1s - consider shorter sentences)")

    # 4. Save for Quality Check
    output_path = "output/latency_test.wav"
    os.makedirs("logs", exist_ok=True)
    sf.write(output_path, samples, sample_rate)
    print(f"\nTest audio saved to: {output_path}")

if __name__ == "__main__":
    run_benchmark()