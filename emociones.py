"""
Detección de emociones en una foto usando la API de Luxand.

El token se lee de la variable de entorno LUXAND_API_TOKEN.
Crea un archivo .env (o exporta la variable) antes de ejecutar:

    export LUXAND_API_TOKEN="tu_token_aqui"
    python emociones.py
"""

import os
import requests

API_TOKEN = os.environ.get("LUXAND_API_TOKEN", "")


def emociones(ruta_imagen):
    if not API_TOKEN:
        raise SystemExit(
            "Falta LUXAND_API_TOKEN. Definelo en el entorno o en un archivo .env "
            "(ver .env.example)."
        )

    url = "https://api.luxand.cloud/photo/emotions"
    headers = {"token": API_TOKEN}

    with open(ruta_imagen, "rb") as foto:
        response = requests.post(url, headers=headers, files={"photo": foto})

    if response.status_code == 200:
        return response.json()

    print("Error:", response.text)
    return None


if __name__ == "__main__":
    resultado = emociones("imagenes/foto.jpg")
    print(resultado)
