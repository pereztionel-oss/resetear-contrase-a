import httpx
from config import settings
from auth.token_manager import get_auth_headers
import json

def capture_all_data():
    """Capturar todas las respuestas y buscar el token misterioso"""
    
    print("\n" + "=" * 80)
    print("🔍 CAPTURANDO TODOS LOS DATOS")
    print("=" * 80)
    
    # Obtener auth_token de login
    auth_headers = get_auth_headers()
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")
    
    print(f"\n✅ Auth Token de login (primeros 100 caracteres):")
    print(f"   {auth_token[:100]}...")
    
    # Paso 1: GET password-criteria
    print(f"\n\n{'='*80}")
    print(f"PASO 1: GET /security/password-criteria")
    print(f"{'='*80}")
    
    url_criteria = f"{settings.BASE_URL}/api/v1/security/password-criteria"
    response_criteria = httpx.get(
        url_criteria,
        headers={"Authorization": f"Bearer {auth_token}"},
        timeout=300,
        trust_env=False
    )
    
    print(f"Status: {response_criteria.status_code}")
    print(f"\nHeaders de respuesta:")
    for k, v in response_criteria.headers.items():
        if 'token' in k.lower() or 'auth' in k.lower() or 'set-cookie' in k.lower():
            print(f"   ⭐ {k}: {v}")
        else:
            print(f"   {k}: {v}")
    
    criteria = response_criteria.json().get('data', {})
    
    # Paso 2: POST password-generate/create
    print(f"\n\n{'='*80}")
    print(f"PASO 2: POST /security/passwordgenerate/create")
    print(f"{'='*80}")
    
    url_gen = f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create"
    
    payload_gen = {
        "length": criteria.get('minimumLength', 4),
        "alphabeticMinimum": criteria.get('alphabeticMinimum', 10),
        "numericMinimum": criteria.get('numericMinimum', 1),
        "specialMinimum": criteria.get('specialMinimum', 1),
        "lowercaseMinimum": criteria.get('lowercaseMinimum', 1),
        "uppercaseMinimum": criteria.get('uppercaseMinimum', 1),
    }
    
    # Usar httpx.Client para mantener cookies
    with httpx.Client(timeout=300, trust_env=False) as client:
        response_gen = client.post(
            url_gen,
            json=payload_gen,
            headers={"Authorization": f"Bearer {auth_token}"}
        )
    
    print(f"Status: {response_gen.status_code}")
    print(f"\nHeaders de respuesta:")
    for k, v in response_gen.headers.items():
        if 'token' in k.lower() or 'auth' in k.lower() or 'set-cookie' in k.lower():
            print(f"   ⭐ {k}: {v}")
        else:
            print(f"   {k}: {v}")
    
    password = response_gen.json().get('data')
    print(f"\nPassword generada: {password}")
    
    # Paso 3: Buscar en el response cookies
    print(f"\n\nCookies en response:")
    if response_gen.cookies:
        for cookie_name, cookie_value in response_gen.cookies.items():
            print(f"   ⭐ {cookie_name}: {cookie_value}")
    else:
        print(f"   (No hay cookies)")
    
    # Paso 4: Intentar reset con el auth_token
    print(f"\n\n{'='*80}")
    print(f"INTENTO 1: Usar auth_token en el body")
    print(f"{'='*80}")
    
    user_id = "423f9b0d0a974679be605388f6763459"
    
    payload_reset = {
        "userId": user_id,
        "password": password,
        "token": auth_token
    }
    
    response_reset = httpx.post(
        f"{settings.BASE_URL}/api/v1/user/reset",
        json=payload_reset,
        headers={"Content-Type": "application/json"},
        timeout=300,
        trust_env=False
    )
    
    print(f"Status: {response_reset.status_code}")
    print(f"Response: {response_reset.text[:200]}")
    
    if response_reset.status_code == 200:
        print(f"\n✅ ¡FUNCIONÓ CON AUTH_TOKEN!")
        return
    
    # Paso 5: Si no funciona, analizar la estructura del error
    print(f"\n\n{'='*80}")
    print(f"ANÁLISIS: ¿De dónde debe venir el token?")
    print(f"{'='*80}")
    
    print(f"\nPositibilidades:")
    print(f"1. El token viene de un header de response anterior")
    print(f"2. El token viene de una cookie")
    print(f"3. El token viene del localStorage (lado cliente)")
    print(f"4. El token se genera de otra manera")
    
    print(f"\nLos headers que vimos con 'token' o 'auth':")
    todos_headers = {}
    
    for k, v in response_criteria.headers.items():
        if 'token' in k.lower() or 'auth' in k.lower():
            todos_headers[f"criteria-{k}"] = v
    
    for k, v in response_gen.headers.items():
        if 'token' in k.lower() or 'auth' in k.lower():
            todos_headers[f"gen-{k}"] = v
    
    if todos_headers:
        print(f"\nHeaders con 'token' o 'auth':")
        for k, v in todos_headers.items():
            print(f"   {k}: {v[:100]}...")
    else:
        print(f"\n❌ No hay headers con 'token' o 'auth'")
    
    # Paso 6: Comparar tokens
    print(f"\n\n{'='*80}")
    print(f"COMPARACIÓN DE TOKENS")
    print(f"{'='*80}")
    
    print(f"\nAuth Token de login:")
    print(f"   Primeros 50 caracteres: {auth_token[:50]}")
    print(f"   Últimos 50 caracteres: {auth_token[-50:]}")
    print(f"   Longitud: {len(auth_token)}")
    
    print(f"\n¿El token que necesitamos está en algún header?")
    for k, v in response_gen.headers.items():
        if len(str(v)) > 100:
            if 'eyJ' in str(v):
                print(f"   ⭐ Posible token en header '{k}':")
                print(f"      {str(v)[:100]}...")

if __name__ == "__main__":
    capture_all_data()