import httpx
from config import settings
from auth.token_manager import get_auth_headers
import json

def test_reset_variations():
    """Probar diferentes formas de resetear contraseña"""
    
    print("\n" + "=" * 80)
    print("🔍 DEBUGGING: Diferentes formas de autenticación en /user/reset")
    print("=" * 80)
    
    # Obtener token
    auth_headers = get_auth_headers()
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")
    
    # Generar password
    payload_gen = {
        "length": 4,
        "alphabeticMinimum": 10,
        "numericMinimum": 1,
        "specialMinimum": 1,
        "lowercaseMinimum": 1,
        "uppercaseMinimum": 1,
    }
    
    response_gen = httpx.post(
        f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create",
        json=payload_gen,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {auth_token}"
        },
        timeout=300,
        trust_env=False
    )
    
    password = response_gen.json().get('data')
    user_id = "423f9b0d0a974679be605388f6763459"
    
    print(f"\n📝 Password generada: {password}")
    print(f"👤 User ID: {user_id}")
    
    url = f"{settings.BASE_URL}/api/v1/user/reset"
    
    # Variación 1: Sin token en body, con Authorization header
    print(f"\n\n{'='*80}")
    print(f"TEST 1: Sin token en body, CON Authorization header")
    print(f"{'='*80}")
    
    payload = {
        "userId": user_id,
        "password": password
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print(f"📦 Payload (sin token): {json.dumps(payload, indent=2)}")
    print(f"📦 Headers: Content-Type + Authorization header")
    
    response = httpx.post(url, json=payload, headers=headers, timeout=300, trust_env=False)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print(f"✅ ¡ÉXITO! El endpoint NO requiere token en body, solo Authorization header")
        return
    
    # Variación 2: Token en body, CON Authorization header
    print(f"\n\n{'='*80}")
    print(f"TEST 2: CON token en body, CON Authorization header")
    print(f"{'='*80}")
    
    payload = {
        "userId": user_id,
        "password": password,
        "token": auth_token
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print(f"📦 Payload (con token): {json.dumps({**payload, 'token': 'auth_token...'})}")
    print(f"📦 Headers: Content-Type + Authorization header")
    
    response = httpx.post(url, json=payload, headers=headers, timeout=300, trust_env=False)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print(f"✅ ¡ÉXITO! Requiere token en body Y Authorization header")
        return
    
    # Variación 3: Solo Authorization header, payload minimalista
    print(f"\n\n{'='*80}")
    print(f"TEST 3: Payload minimalista, CON Authorization header")
    print(f"{'='*80}")
    
    payload = {
        "userId": user_id,
        "password": password
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print(f"📦 Payload: {json.dumps(payload)}")
    print(f"📦 Headers: Authorization header")
    
    response = httpx.post(url, json=payload, headers=headers, timeout=300, trust_env=False)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print(f"✅ ¡ÉXITO!")
        return
    
    # Variación 4: Verificar que el endpoint se recibe correctamente
    print(f"\n\n{'='*80}")
    print(f"TEST 4: OPTIONS request (verificar que endpoint existe)")
    print(f"{'='*80}")
    
    response = httpx.options(url, timeout=300, trust_env=False)
    print(f"Status: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    
    # Variación 5: Probar sin ningún tipo de autenticación (por si acaso)
    print(f"\n\n{'='*80}")
    print(f"TEST 5: Sin autenticación (baseline)")
    print(f"{'='*80}")
    
    payload = {
        "userId": user_id,
        "password": password
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = httpx.post(url, json=payload, headers=headers, timeout=300, trust_env=False)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
    
    print(f"\n\n❌ Ninguno de los tests funcionó")
    print(f"El endpoint /user/reset parece requerir un mecanismo de autenticación diferente")

if __name__ == "__main__":
    test_reset_variations()