import requests

# Modèle Ollama utilisé par le test : changez seulement cette ligne.
MODEL = "qwen2.5:7b"

URL = "http://localhost:11434/api/generate"
payload = {
    "model": MODEL,
    "prompt": "Réponds en une phrase : bonjour",
    "stream": False,
}

resp = requests.post(URL, json=payload, timeout=600)
resp.raise_for_status()
print(f"Modèle : {MODEL}")
print("Réponse Ollama :", resp.json()["response"].strip())
