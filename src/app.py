# src/app.py

from flask import Flask, request, jsonify
from config import config
from src.lm_studio_handler import get_llm_response
from src.tts_handler import generate_speech

app = Flask(__name__)

@app.route("/chat", methods=["POST"])
def chat():
    """
    Handles the chat interaction.
    Accepts a user's prompt, gets a response from the LLM,
    generates speech from that response, and returns the details.
    """
    # 1. Get user input from the request
    data = request.get_json()
    if not data or "user_input" not in data:
        return jsonify({"error": "Missing 'user_input' in request body"}), 400
    
    user_input = data["user_input"]
    print(f"Received user input: {user_input}")

    # 2. Call the LM Studio Handler to get the text response (now a generator)
    llm_text_generator = get_llm_response(user_input)
    
    llm_text = ""
    try:
        for chunk in llm_text_generator:
            if "error" in chunk.lower():
                return jsonify({"error": chunk}), 500
            llm_text += chunk + " "
        llm_text = llm_text.strip()
    except Exception as e:
        return jsonify({"error": f"Error during streaming: {e}"}), 500
    
    if not llm_text:
        return jsonify({"error": "Empty response from LLM"}), 500
    
    print(f"LLM Response: {llm_text}")

    # 3. Pass the LLM's text to the TTS Handler to generate audio
    audio_data = generate_speech(llm_text)
    if not audio_data:
        return jsonify({"error": "Failed to generate speech"}), 500

    print(f"Generated audio at: {audio_data['file_path']} (Duration: {audio_data['duration']:.2f}s)")

    # 4. Return the combined response
    response_payload = {
        "llm_response": llm_text,
        "audio_file_path": audio_data["file_path"],
        "audio_duration": audio_data["duration"]
    }
    
    return jsonify(response_payload), 200

if __name__ == "__main__":
    print("Starting Flask backend server...")
    # Running on host and port from config, with debug mode enabled.
    # Debug mode provides helpful error pages and auto-reloads the server on code changes.
    app.run(host=config.FLASK_HOST, port=config.FLASK_PORT, debug=True)
