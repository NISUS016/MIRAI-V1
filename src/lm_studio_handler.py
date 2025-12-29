# src/lm_studio_handler.py

import requests
import json
import os
import re # Added for sentence splitting
from config import config

def _get_system_prompt() -> str:
    """Reads the system prompt from the configured file."""
    system_prompt_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'system_prompt.txt')
    try:
        with open(system_prompt_path, "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"Warning: system_prompt.txt not found at {system_prompt_path}. Using default prompt.")
        return "You are a helpful assistant."
    except Exception as e:
        print(f"Error reading system_prompt.txt at {system_prompt_path}: {e}. Using default prompt.")
        return "You are a helpful assistant."

SYSTEM_PROMPT = _get_system_prompt()
# MAX_WORDS is no longer strictly used for truncation, but good to keep as a reference
# The sentence splitting logic now dictates the response length more directly.
MAX_WORDS = 80 

def get_llm_response(messages_or_prompt):
    """
    Sends a conversation history or a single prompt to the LLM and gets a streaming response.
    
    Args:
        messages_or_prompt: Either a list of message objects [{"role": "...", "content": "..."}]
                           or a single string (user prompt).
    """
    headers = {"Content-Type": "application/json"}
    
    # Determine if we are receiving a full history or just a prompt
    if isinstance(messages_or_prompt, str):
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": messages_or_prompt}
        ]
    else:
        # It's already a list of messages, create a copy to avoid side effects
        messages = list(messages_or_prompt)
        # Ensure system prompt is at the top if not present
        if not any(m["role"] == "system" for m in messages):
            messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
    
    data = {
        "model": config.LM_STUDIO_MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 150, # Increased slightly for more natural flow
        "presence_penalty": 0.6,
        "stream": True
    }

    try:
        response = requests.post(
            config.LM_STUDIO_URL,
            headers=headers,
            data=json.dumps(data),
            timeout=120,
            stream=True
        )
        
        # Check for a successful response
        response.raise_for_status()
        
        buffer = ""
        token_count = 0
        # Common abbreviations that shouldn't end a sentence
        abbreviations = r'\b(Mr|Mrs|Ms|Dr|Jr|Sr|Prof|St|Capt|Gen|Sen|Rep|Gov|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec|vs)$'
        
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8').strip()
                if decoded_line.startswith("data: "):
                    content = decoded_line[6:]
                    if content == "[DONE]":
                        break
                    
                    try:
                        chunk = json.loads(content)
                        delta = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if not delta:
                            continue
                        
                        buffer += delta
                        token_count += 1
                        
                        # ADAPTIVE INTONATION & AGGRESSIVE PIPELINING
                        
                        # 1. Sub-sentence yielding on commas/semicolons if > 12 words
                        word_count = len(buffer.split())
                        if word_count > 12:
                            # Look for comma or semicolon followed by space
                            sub_parts = re.split(r'([,;])\s+', buffer)
                            if len(sub_parts) > 1:
                                # Yield the part including the punctuation + ellipsis for intonation
                                part_to_yield = sub_parts[0] + sub_parts[1]
                                yield part_to_yield.strip() + "..." 
                                buffer = " ".join(sub_parts[2:])
                                token_count = 0
                                continue

                        # 2. Yield if no punctuation found within 20 tokens
                        if token_count >= 20:
                            # Yield current buffer with ellipsis and reset
                            yield buffer.strip() + "..."
                            buffer = ""
                            token_count = 0
                            continue

                        # 3. Standard sentence end detection
                        if re.search(r'[.!?](?:\s+|$)', buffer):
                            parts = re.split(r'(?<=[.!?])\s+', buffer)
                            
                            if len(parts) > 1:
                                yield_idx = 0
                                while yield_idx < len(parts) - 1:
                                    current_part = parts[yield_idx].strip()
                                    check_text = re.sub(r'[.!?]$', '', current_part)
                                    if not re.search(abbreviations, check_text, re.I):
                                        yield current_part
                                        yield_idx += 1
                                        buffer = " ".join(parts[yield_idx:])
                                        token_count = 0
                                    else:
                                        parts[yield_idx+1] = parts[yield_idx] + " " + parts[yield_idx+1]
                                        yield_idx += 1
                                        buffer = " ".join(parts[yield_idx:])
                                        
                    except json.JSONDecodeError:
                        continue
        
        # Yield any remaining text
        if buffer.strip():
            yield buffer.strip()

    except requests.exceptions.RequestException as e:
        error_message = f"Error: Connection error: {e}"
        print(error_message)
        yield error_message
    except Exception as e:
        error_message = f"Error: An unexpected error occurred: {e}"
        print(error_message)
        yield error_message

if __name__ == '__main__':
    # This block allows for direct testing of the handler
    print("--- Testing LM Studio Handler (Adaptive Intonation) ---")
    test_prompt = "Explain quantum physics with many commas."
    print(f"\nSending prompt: '{test_prompt}'")
    
    for sentence in get_llm_response(test_prompt):
        print(f"Yielded Part: '{sentence}'")