"""
Script para probar diferentes estructuras de payload con el campo 'dto'.
"""

import httpx
from config import settings
import json

def test_dto_structures():
    """Probar diferentes estructuras con el campo dto."""
    
    # Login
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
    
    if "token" in login_data:
        token = login_data["token"].get("access_Token") or login_data["token"]
    else:
        token = login_data.get("access_Token") or login_data.get("token")
    
    print(f"✅ Token obtenido: {token[:50]}...")
    
    # Obtener criterios
    print("\n" + "=" * 80)
    print("2️⃣ OBTENIENDO CRITERIOS Y GENERANDO CONTRASEÑA")
    print("=" * 80)
    
    criteria_url = f"{settings.BASE_URL}/api/v1/security/password-criteria"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    response = httpx.get(criteria_url, headers=headers, timeout=httpx.Timeout(60), trust_env=False)
    response.raise_for_status()
    criteria_data = response.json()
    criteria = criteria_data.get('data', {})
    
    # Generar contraseña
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
    
    # Probar diferentes estructuras
    print("\n" + "=" * 80)
    print("3️⃣ PROBANDO DIFERENTES ESTRUCTURAS DE PAYLOAD CON 'dto'")
    print("=" * 80)
    
    user_id = "423f9b0d0a974679be605388f6763459"
    reset_url = f"{settings.BASE_URL}/api/v1/user/reset"
    headers_with_auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # ESTRUCTURA 1: dto como objeto con los campos dentro
    print("\n🔬 ESTRUCTURA 1: dto como objeto contenedor")
    try:
        payload = {
            "dto": {
                "userId": user_id,
                "password": password,
                "token": token
            }
        }
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.text}")
        if response.status_code == 200:
            print("\n🎉 ¡ÉXITO! Esta estructura funciona")
            return
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # ESTRUCTURA 2: campos directos + dto vacío
    print("\n🔬 ESTRUCTURA 2: Campos directos + dto vacío")
    try:
        payload = {
            "userId": user_id,
            "password": password,
            "token": token,
            "dto": {}
        }
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.text}")
        if response.status_code == 200:
            print("\n🎉 ¡ÉXITO! Esta estructura funciona")
            return
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # ESTRUCTURA 3: dto con campos + campos duplicados afuera
    print("\n🔬 ESTRUCTURA 3: dto con campos + campos duplicados afuera")
    try:
        payload = {
            "dto": {
                "userId": user_id,
                "password": password,
                "token": token
            },
            "userId": user_id,
            "password": password,
            "token": token
        }
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.text}")
        if response.status_code == 200:
            print("\n🎉 ¡ÉXITO! Esta estructura funciona")
            return
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # ESTRUCTURA 4: Solo dto con password y userId (token en header)
    print("\n🔬 ESTRUCTURA 4: dto solo con userId y password (token solo en header)")
    try:
        payload = {
            "dto": {
                "userId": user_id,
                "password": password
            }
        }
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.text}")
        if response.status_code == 200:
            print("\n🎉 ¡ÉXITO! Esta estructura funciona")
            return
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # ESTRUCTURA 5: Array de dto
    print("\n🔬 ESTRUCTURA 5: dto como array")
    try:
        payload = {
            "dto": [{
                "userId": user_id,
                "password": password,
                "token": token
            }]
        }
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.text}")
        if response.status_code == 200:
            print("\n🎉 ¡ÉXITO! Esta estructura funciona")
            return
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 80)
    print("❌ Ninguna estructura funcionó - revisar documentación del API")
    print("=" * 80)


if __name__ == "__main__":
    test_dto_structures()