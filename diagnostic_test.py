"""
Script de diagnóstico para entender el flujo de reset de contraseña.

El problema: el endpoint /api/v1/user/reset rechaza el token con 401.
Posibles causas:
1. Necesita un token DIFERENTE (no el de login)
2. El token debe obtenerse de otro endpoint primero
3. El formato del token en el body es incorrecto
"""

import httpx
from config import settings
import json

def test_different_token_formats():
    """Probar diferentes formatos de envío del token."""
    
    # Primero hacer login
    print("=" * 80)
    print("1️⃣ HACIENDO LOGIN")
    print("=" * 80)
    
    login_url = f"{settings.BASE_URL}/api/v1/token/create-token"
    login_payload = {
        "user": settings.API_USER,
        "password": settings.API_PASSWORD,
        "frontendUrl": "http://149.130.184.41"
    }
    
    response = httpx.post(
        url=login_url,
        json=login_payload,
        headers={"Content-Type": "application/json"},
        timeout=httpx.Timeout(60),
        trust_env=False,
    )
    
    response.raise_for_status()
    login_data = response.json()
    
    # Obtener token
    if "token" in login_data:
        token = login_data["token"].get("access_Token") or login_data["token"]
    else:
        token = login_data.get("access_Token") or login_data.get("token")
    
    print(f"✅ Token obtenido: {token[:50]}...")
    print(f"📊 Response completo del login:")
    print(json.dumps(login_data, indent=2))
    
    # Obtener criterios de contraseña
    print("\n" + "=" * 80)
    print("2️⃣ OBTENIENDO CRITERIOS DE CONTRASEÑA")
    print("=" * 80)
    
    criteria_url = f"{settings.BASE_URL}/api/v1/security/password-criteria"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    response = httpx.get(criteria_url, headers=headers, timeout=httpx.Timeout(60), trust_env=False)
    response.raise_for_status()
    criteria_data = response.json()
    criteria = criteria_data.get('data', {})
    
    print(f"✅ Criterios: {criteria}")
    
    # Generar contraseña
    print("\n" + "=" * 80)
    print("3️⃣ GENERANDO CONTRASEÑA")
    print("=" * 80)
    
    gen_url = f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create"
    gen_payload = {
        "length": criteria.get('minimumLength', 12),
        "alphabeticMinimum": criteria.get('alphabeticMinimum', 10),
        "numericMinimum": criteria.get('numericMinimum', 1),
        "specialMinimum": criteria.get('specialMinimum', 1),
        "lowercaseMinimum": criteria.get('lowercaseMinimum', 1),
        "uppercaseMinimum": criteria.get('uppercaseMinimum', 1),
    }
    
    response = httpx.post(gen_url, json=gen_payload, headers=headers, timeout=httpx.Timeout(60), trust_env=False)
    response.raise_for_status()
    gen_data = response.json()
    password = gen_data.get('data')
    
    print(f"✅ Contraseña generada: {password}")
    
    # Ahora probar DIFERENTES formatos de token para el reset
    print("\n" + "=" * 80)
    print("4️⃣ PROBANDO DIFERENTES FORMATOS DE TOKEN PARA RESET")
    print("=" * 80)
    
    user_id = "423f9b0d0a974679be605388f6763459"
    reset_url = f"{settings.BASE_URL}/api/v1/user/reset"
    
    # TEST 1: Sin token en body, solo en header
    print("\n🔬 TEST 1: Sin token en body, solo Authorization header")
    try:
        payload = {"userId": user_id, "password": password}
        headers_with_auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # TEST 2: Token en body, sin header
    print("\n🔬 TEST 2: Token en body, sin Authorization header")
    try:
        payload = {"userId": user_id, "password": password, "token": token}
        headers_no_auth = {"Content-Type": "application/json"}
        response = httpx.post(reset_url, json=payload, headers=headers_no_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # TEST 3: Token en body Y en header
    print("\n🔬 TEST 3: Token en body Y Authorization header")
    try:
        payload = {"userId": user_id, "password": password, "token": token}
        headers_both = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        response = httpx.post(reset_url, json=payload, headers=headers_both, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # TEST 4: Verificar si hay algún endpoint para obtener reset token
    print("\n🔬 TEST 4: Buscando endpoint de reset token")
    print("   Posibles endpoints a investigar:")
    print("   - /api/v1/user/reset-token")
    print("   - /api/v1/security/reset-token")
    print("   - /api/v1/token/reset")
    
    possible_endpoints = [
        "/api/v1/user/reset-token",
        "/api/v1/security/reset-token", 
        "/api/v1/token/reset",
        "/api/v1/user/request-reset",
    ]
    
    for endpoint in possible_endpoints:
        url = f"{settings.BASE_URL}{endpoint}"
        print(f"\n   Probando: {url}")
        try:
            # Intentar GET
            response = httpx.get(url, headers=headers, timeout=httpx.Timeout(10), trust_env=False)
            print(f"      GET Status: {response.status_code} - {response.text[:100]}")
        except Exception as e:
            print(f"      GET Error: {str(e)[:80]}")
        
        try:
            # Intentar POST con userId
            response = httpx.post(url, json={"userId": user_id}, headers=headers, timeout=httpx.Timeout(10), trust_env=False)
            print(f"      POST Status: {response.status_code} - {response.text[:100]}")
        except Exception as e:
            print(f"      POST Error: {str(e)[:80]}")


if __name__ == "__main__":
    test_different_token_formats()