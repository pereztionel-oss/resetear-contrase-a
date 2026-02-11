import httpx
from config import settings
from auth.token_manager import get_auth_headers
import json

def debug_password_generate():
    """Analizar en detalle la respuesta de passwordgenerate/create"""
    
    print("\n" + "=" * 80)
    print("🔍 DEBUGGING: Endpoint /passwordgenerate/create")
    print("=" * 80)
    
    # Obtener token
    auth_headers = get_auth_headers()
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")
    
    url = f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create"
    
    payload = {
        "length": 4,
        "alphabeticMinimum": 10,
        "numericMinimum": 1,
        "specialMinimum": 1,
        "lowercaseMinimum": 1,
        "uppercaseMinimum": 1,
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print(f"\n📍 URL: {url}")
    print(f"📦 Headers:")
    for k, v in headers.items():
        if k == "Authorization":
            print(f"   {k}: Bearer {v[7:50]}...")
        else:
            print(f"   {k}: {v}")
    
    print(f"📦 Payload: {json.dumps(payload, indent=2)}")
    
    response = httpx.post(
        url,
        json=payload,
        headers=headers,
        timeout=300,
        trust_env=False
    )
    
    print(f"\n✅ Response Status: {response.status_code}")
    print(f"✅ Response Headers:")
    for k, v in response.headers.items():
        print(f"   {k}: {v}")
    
    print(f"\n✅ Response Body (raw):")
    print(response.text)
    
    print(f"\n✅ Response JSON:")
    data = response.json()
    print(json.dumps(data, indent=2))
    
    # Buscar token en diferentes lugares
    print(f"\n🔍 Analizando respuesta:")
    print(f"   - Type of data: {type(data)}")
    print(f"   - Keys in data: {data.keys() if isinstance(data, dict) else 'N/A'}")
    
    if isinstance(data, dict):
        for key in data:
            value = data[key]
            print(f"   - data['{key}']: type={type(value).__name__}, value={str(value)[:100]}")
            
            # Si es un objeto, explorar su contenido
            if isinstance(value, dict):
                for subkey in value:
                    subvalue = value[subkey]
                    print(f"       - ['{subkey}']: {str(subvalue)[:100]}")

def debug_reset():
    """Intentar reset con diferentes variaciones de token"""
    
    print("\n\n" + "=" * 80)
    print("🔍 DEBUGGING: Endpoint /user/reset (Probando diferentes tokens)")
    print("=" * 80)
    
    # Obtener token y password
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
    
    # Probar diferentes variaciones
    test_cases = [
        ("auth_token en body", auth_token),
        ("password como token", password),
        ("UUID vacío", ""),
        ("'token' literal", "token"),
    ]
    
    for test_name, test_token in test_cases:
        print(f"\n\n{'='*80}")
        print(f"TEST: {test_name}")
        print(f"{'='*80}")
        
        payload = {
            "userId": user_id,
            "password": password,
            "token": test_token
        }
        
        print(f"📦 Payload: {json.dumps({**payload, 'token': f'{test_token[:30]}...'}, indent=2)}")
        
        response = httpx.post(
            f"{settings.BASE_URL}/api/v1/user/reset",
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0"
            },
            timeout=300,
            trust_env=False
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print(f"✅ ¡ÉXITO CON: {test_name}!")
            print(f"   Token usado: {test_token[:50]}...")
            return test_token

if __name__ == "__main__":
    debug_password_generate()
    winning_token = debug_reset()
    
    if winning_token:
        print(f"\n\n✅ SOLUCIÓN ENCONTRADA!")
        print(f"El token correcto es: {winning_token[:100]}...")