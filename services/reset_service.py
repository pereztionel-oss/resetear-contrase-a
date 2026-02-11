from auth.token_manager import get_auth_headers
from config import settings
from security.password_generator import generate
from security.crypto_manager import encrypt
from datetime import datetime
from pathlib import Path
import httpx

OUTPUT_FILE = Path("outputs/passwords_qa.enc")


def reset_password(user_id: str):
    password = generate()
    auth_headers = get_auth_headers()
    
    # ✅ CORRECCIÓN: El token va en el BODY del request, no en el header
    # Extraer el token del Authorization header
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")

    # Payload structure - ✅ AHORA INCLUYE EL TOKEN
    payload = {
        "userId": user_id,
        "password": password,
        "token": auth_token  # ← EL TOKEN VA AQUÍ, NO EN EL HEADER
    }

    # Headers - SIN Authorization, solo Content-Type y Accept
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    
    print(f"📍 Endpoint: {settings.BASE_URL}{settings.RESET_ENDPOINT}")
    print(f"📦 Payload keys: userId, password, token")
    print(f"📦 Token length: {len(auth_token)}")

    with httpx.Client(timeout=3600, verify=True) as client:
        print(f"\n📊 DEBUG - Request Details:")
        print(f"URL: {settings.BASE_URL}{settings.RESET_ENDPOINT}")
        print(f"Headers: {headers}")
        print(f"Payload keys: {list(payload.keys())}")
        
        r = client.post(
            f"{settings.BASE_URL}{settings.RESET_ENDPOINT}",
            json=payload,
            headers=headers
        )

    print("🔁 reset STATUS:", r.status_code)

    if r.status_code != 200:
        print(r.text)
        raise Exception("Error al resetear contraseña")

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    with OUTPUT_FILE.open("a") as f:
        f.write(f"{user_id}|{encrypt(password)}|{datetime.now()}\n")

    print("✅ Contraseña reseteada")