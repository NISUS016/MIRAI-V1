# src/test_api.py

import requests
import json

def test_flask_api():
    """
    Sends a POST request to the Flask /chat endpoint and validates the response.
    """
    print("--- Testing Flask API ---")

    # Define the API endpoint
    api_url = "http://localhost:5000/chat"
    
    # Define the JSON payload
    payload = {"user_input": "Who are you?"}

    print(f"Sending POST request to: {api_url}")
    print(f"Payload: {json.dumps(payload)}\n")

    try:
        # Send the POST request
        response = requests.post(api_url, json=payload, timeout=30) # 30-second timeout

        print(f"Received response status code: {response.status_code}")
        print(f"Received response JSON: {response.json()}\n")

        # Validate the response status code
        if response.status_code == 200:
            print("Status code is 200 OK - SUCCESS")
        else:
            print(f"Status code is {response.status_code} - FAILED")
            if response.json():
                print(f"Error details: {response.json().get('error', 'No error message provided.')}")
            return False

        # Validate the response content
        response_data = response.json()
        required_keys = ["llm_response", "audio_file_path", "audio_duration"]
        
        all_keys_present = True
        for key in required_keys:
            if key not in response_data:
                print(f"Missing required key in response: '{key}' - FAILED")
                all_keys_present = False
        
        if all_keys_present:
            print("All required keys are present in the response - SUCCESS")
            print(f"  LLM Response: {response_data.get('llm_response')}")
            print(f"  Audio File Path: {response_data.get('audio_file_path')}")
            print(f"  Audio Duration: {response_data.get('audio_duration'):.2f}s")
            return True
        else:
            print("Missing required keys - FAILED")
            return False

    except requests.exceptions.ConnectionError:
        print(f"Connection Error: Could not connect to the Flask server at {api_url}.")
        print("Please ensure the Flask server (src/app.py) is running.")
        return False
    except requests.exceptions.Timeout:
        print(f"Timeout Error: The request to {api_url} timed out after 30 seconds.")
        print("This might indicate the Flask server is slow to respond or is stuck.")
        return False
    except requests.exceptions.RequestException as e:
        print(f"An unexpected request error occurred: {e}")
        return False
    except json.JSONDecodeError:
        print("Error: Failed to decode JSON from response.")
        print(f"Response content: {response.text}")
        return False
    
    finally:
        print("\n--- Flask API Test Complete ---")


if __name__ == "__main__":
    # Ensure the Flask server is running before executing this script.
    test_flask_api()
