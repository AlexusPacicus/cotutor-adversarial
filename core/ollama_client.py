import logging
import requests
from typing import List, Optional

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"

def get_embedding(text: str, model: str = "bge-m3", timeout: int = 20) -> List[float]:
    """
    Obtiene el vector semántico (embedding) de un texto dado mediante la API local de Ollama.
    
    Argumentos:
        text (str): El texto a vectorizar.
        model (str): El nombre del modelo a utilizar en Ollama. Por defecto "bge-m3".
        timeout (int): Tiempo máximo de espera para la solicitud HTTP en segundos.
        
    Devuelve:
        List[float]: Una lista de números float (vector). Devuelve lista vacía en caso de falla.
    """
    if not text or not str(text).strip():
        return []
        
    payload = {
        "model": model,
        "prompt": text
    }
    
    try:
        response = requests.post(OLLAMA_EMBED_URL, json=payload, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        
        # La API de Ollama (/api/embeddings) retorna el vector bajo la llave "embedding"
        embedding = data.get("embedding", [])
        return embedding
        
    except requests.exceptions.ConnectionError:
        logging.error("No se pudo conectar a la base de Ollama local (localhost:11434). ¿Está ejecutándose?")
        return []
    except requests.exceptions.Timeout:
        logging.error(f"Timeout al intentar obtener el embedding del texto (modelo={model}).")
        return []
    except Exception as e:
        logging.error(f"Error inesperado al generar el embedding vía Ollama: {e}")
        return []
