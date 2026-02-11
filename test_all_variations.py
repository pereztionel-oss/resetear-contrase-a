import httpx
from config import settings
from auth.token_manager import get_auth_headers
import json

def test_with_all_headers():
    """Probar reset con todos los headers posibles que envía el navegador"""
    
    print("\n" + "=" * 80)
    print("🔍 TEST: Replicar solicitud del navegador")
    print("=" * 80)
    
    # Obtener token
    auth_headers = get_auth_headers()
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")
    
    # Generar password
    url_gen = f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create"
    response_gen = httpx.post(
        url_gen,
        json={
            "length": 4,
            "alphabeticMinimum": 10,
            "numericMinimum": 1,
            "specialMinimum": 1,
            "lowercaseMinimum": 1,
            "uppercaseMinimum": 1,
        },
        headers={"Authorization": f"Bearer {auth_token}"},
        timeout=300,
        trust_env=False
    )
    
    password = response_gen.json().get('data')
    user_id = "423f9b0d0a974679be605388f6763459"
    
    # Payload que sabemos que funciona (del navegador)
    payload = {
        "userId": user_id,
        "password": password,
        "token": auth_token
    }
    
    # PRUEBA 1: Headers minimalistas (como ahora)
    print(f"\n{'='*80}")
    print(f"PRUEBA 1: Headers minimalistas (ACTUAL)")
    print(f"{'='*80}")
    
    headers_1 = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    
    print(f"Headers: {json.dumps(headers_1, indent=2)}")
    response_1 = httpx.post(
        f"{settings.BASE_URL}/api/v1/user/reset",
        json=payload,
        headers=headers_1,
        timeout=300,
        trust_env=False
    )
    print(f"Status: {response_1.status_code}")
    print(f"Response: {response_1.text[:100]}")
    
    # PRUEBA 2: Con Authorization header
    print(f"\n{'='*80}")
    print(f"PRUEBA 2: CON Authorization header")
    print(f"{'='*80}")
    
    headers_2 = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print(f"Headers: Content-Type + Accept + User-Agent + Authorization")
    response_2 = httpx.post(
        f"{settings.BASE_URL}/api/v1/user/reset",
        json=payload,
        headers=headers_2,
        timeout=300,
        trust_env=False
    )
    print(f"Status: {response_2.status_code}")
    print(f"Response: {response_2.text[:100]}")
    
    if response_2.status_code == 200:
        print(f"\n✅ ¡¡¡FUNCIONÓ CON AUTHORIZATION HEADER!!!")
        print(f"La solución es agregar Authorization header al /user/reset")
        return
    
    # PRUEBA 3: Headers adicionales típicos de navegador
    print(f"\n{'='*80}")
    print(f"PRUEBA 3: Headers adicionales del navegador")
    print(f"{'='*80}")
    
    headers_3 = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Accept-Language": "es-ES,es;q=0.9",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Authorization": f"Bearer {auth_token}",
        "Origin": "https://fkfzxpjor6d7fpyko7xakxdkvu.apigateway.sa-bogota-1.oci.customer-oci.com",
        "Referer": "https://fkfzxpjor6d7fpyko7xakxdkvu.apigateway.sa-bogota-1.oci.customer-oci.com/",
    }
    
    print(f"Headers: {list(headers_3.keys())}")
    response_3 = httpx.post(
        f"{settings.BASE_URL}/api/v1/user/reset",
        json=payload,
        headers=headers_3,
        timeout=300,
        trust_env=False
    )
    print(f"Status: {response_3.status_code}")
    print(f"Response: {response_3.text[:100]}")
    
    if response_3.status_code == 200:
        print(f"\n✅ ¡¡¡FUNCIONÓ CON HEADERS ADICIONALES!!!")
        return
    
    # PRUEBA 4: Verificar si es problema de case sensitivity
    print(f"\n{'='*80}")
    print(f"PRUEBA 4: Verificar payload (case sensitivity)")
    print(f"{'='*80}")
    
    print(f"Payload actual:")
    print(json.dumps(payload, indent=2))
    
    response_4 = httpx.post(
        f"{settings.BASE_URL}/api/v1/user/reset",
        json=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {auth_token}"
        },
        timeout=300,
        trust_env=False
    )
    print(f"Status: {response_4.status_code}")
    print(f"Response: {response_4.text}")
    
    if response_4.status_code == 200:
        print(f"\n✅ ¡¡¡FUNCIONÓ!!!")
        return
    
    print(f"\n\n❌ Ninguna prueba funcionó")
    print(f"NECESITAMOS: Ver exactamente qué headers/cookies envía el navegador")

if __name__ == "__main__":
    test_with_all_headers()