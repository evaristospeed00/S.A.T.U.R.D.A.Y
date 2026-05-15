import json
import requests
import asyncio
from typing import List, Dict, Any, Optional

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "minimax-m2.1:cloud"

class OllamaClient:
    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name

    def generate_content(self, prompt: str, system_instruction: str = "") -> 'OllamaResponse':
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False
        }
        
        try:
            response = requests.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            return OllamaResponse(data["message"]["content"])
        except Exception as e:
            print(f"[Ollama] Error generating content: {e}")
            return OllamaResponse(f"Error: {e}")

class OllamaResponse:
    def __init__(self, text: str):
        self.text = text

# Compatibilidad con GenerativeModel de genai para hacer el refactor más fácil
class GenerativeModel:
    def __init__(self, model_name: str = MODEL_NAME, system_instruction: str = ""):
        self.model_name = model_name
        self.system_instruction = system_instruction
        self.client = OllamaClient(model_name)
        
    def generate_content(self, prompt: str) -> OllamaResponse:
        return self.client.generate_content(prompt, self.system_instruction)

def configure(api_key: str = ""):
    # Ollama no necesita API key, esta función es solo para compatibilidad
    pass
