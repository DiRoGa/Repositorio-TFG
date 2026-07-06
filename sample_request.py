import requests
import json

url = "http://127.0.0.1:11434/api/chat"

payload = {
    "model" : "gemma3",
    "messages" : [{"role": "user", "content" : "Hello Gemma, how are you"}]   
}

response = requests.post(url, json=payload, stream=True)

if response.status_code == 200:
    print("Respuesta en 'stream' de Ollama:")
    for line in response.iter_lines(decode_unicode=True):
        if line:
            try:
                json_data = json.loads(line)
                if "message" in json_data and "content" in json_data["message"]:
                    print(json_data["message"]["content"], end="")
            except json.JSONDecodeError:
                print(f"Error al procesar la linea: {line}")

else:
    print(f"Error de estado. \nCódigo de estado: {response.status_code} \nMensaje de estado: {response.reason}")
