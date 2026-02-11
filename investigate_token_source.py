import httpx
from config import settings
from auth.token_manager import get_auth_headers
import json
import base64

def decode_jwt(token):
    """Decodificar JWT para ver su contenido"""
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        # Decodificar payload (segunda parte)
        payload = parts[1]
        # Agregar padding si es necesario
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding
        
        decoded = base64.urlsafe_b64decode(payload)
        return json.loads(decoded)
    except:
        return None

def investigate():
    """Investigar la estructura del token y de las respuestas"""
    
    print("\n" + "=" * 80)
    print("🔍 INVESTIGACIÓN: Estructura de Tokens")
    print("=" * 80)
    
    # Obtener auth_token
    auth_headers = get_auth_headers()
    auth_token = auth_headers["Authorization"].replace("Bearer ", "")
    
    # Decodificar auth_token
    print(f"\n📝 DECODIFICANDO AUTH_TOKEN:")
    auth_decoded = decode_jwt(auth_token)
    if auth_decoded:
        print(f"\nContenido del auth_token:")
        print(json.dumps(auth_decoded, indent=2))
        print(f"\nCampos clave:")
        print(f"   - sub: {auth_decoded.get('sub')}")
        print(f"   - tok_type: {auth_decoded.get('tok_type')}")
        print(f"   - client_name: {auth_decoded.get('client_name')}")
    
    # Obtener password
    print(f"\n\n" + "=" * 80)
    print("PASO: Obtener password")
    print("=" * 80)
    
    url_gen = f"{settings.BASE_URL}/api/v1/security/passwordgenerate/create"
    
    payload_gen = {
        "length": 4,
        "alphabeticMinimum": 10,
        "numericMinimum": 1,
        "specialMinimum": 1,
        "lowercaseMinimum": 1,
        "uppercaseMinimum": 1,
    }
    
    response_gen = httpx.post(
        url_gen,
        json=payload_gen,
        headers={"Authorization": f"Bearer {auth_token}"},
        timeout=300,
        trust_env=False
    )
    
    print(f"\nStatus: {response_gen.status_code}")
    print(f"Response JSON:")
    print(json.dumps(response_gen.json(), indent=2))
    
    password = response_gen.json().get('data')
    print(f"\nPassword: {password}")
    
    # Verificar si hay más información en el response
    print(f"\n\n" + "=" * 80)
    print("ANÁLISIS: ¿Hay información adicional en el response?")
    print("=" * 80)
    
    response_data = response_gen.json()
    print(f"\nTodaslas claves en el response:")
    for key in response_data:
        print(f"   - {key}: {type(response_data[key])}")
    
    # Intentar con el navegador: El token que comparti probablemente viene del CONTEXTO de la sesión
    # No es generado por el API, sino que el NAVEGADOR lo obtiene de algún lado
    
    print(f"\n\n" + "=" * 80)
    print("TEORÍA: El Token Viene del NAVEGADOR/CLIENTE")
    print("=" * 80)
    
    print(f"""
El token que el navegador usa para /user/reset NO viene del API.
Probablemente viene de:

1. ✅ LocalStorage del navegador (window.localStorage)
2. ✅ SessionStorage del navegador (window.sessionStorage)  
3. ✅ Cookies (que se envían automáticamente)
4. ✅ Variables en memoria del JavaScript

El NAVEGADOR:
1. Hace login → obtiene auth_token
2. Hace GET /password-criteria + Authorization header
3. Hace POST /passwordgenerate/create + Authorization header → obtiene password
4. Extrae un TOKEN DEL CONTEXTO (localStorage, sessionStorage, etc)
5. Hace POST /user/reset con ese token en el body

NUESTRA TAREA:
Encontrar de dónde saca el navegador ese token.

SOLUCIÓN POSIBLE:
El token probablemente sea el "refresh token" o un "session token" 
diferente al "access token" (auth_token).
""")
    
    # Verificar si el token que compartiste tiene estructura diferente
    print(f"\n" + "=" * 80)
    print("COMPARACIÓN: Token del Navegador vs Auth Token")
    print("=" * 80)
    
    # El token que compartiste del navegador
    navegador_token = "eyJ4NXQjUzI1NiI6ImdrX0xkOWFpdU1fUFlJSzJnTkxZSDcwMWZfYktzVWJLZWhneW53clRoU2ciLCJ4NXQiOiJHbFhRNkEzb3E2RDQyZkdnU3Y2VGdRUEREUHMiLCJraWQiOiJTSUdOSU5HX0tFWSIsImFsZyI6IlJTMjU2In0.eyJjbGllbnRfb2NpZCI6Im9jaWQxLmRvbWFpbmFwcC5vYzEuc2EtYm9nb3RhLTEuYW1hYWFhYWF6YzVrM3R5YXNmY3pxbjQyY2I3bjNvaXp3YWhhdzVrYWZ4bmtpYzZremp5eDNvbXBjbHlxIiwic3ViIjoiNWY4MzIyZDc2NjlkNDQxYmJkNjE0YWI1MjI1MDFiMDYiLCJzaWRsZSI6NDgwLCJ1c2VyLnRlbmFudC5uYW1lIjoiaWRjcy0yODg2MDgxZGFlOWQ0NjNlODgwZGU4YWM0NGIxOTE5NyIsImlzcyI6Imh0dHBzOi8vaWRlbnRpdHkub3JhY2xlY2xvdWQuY29tLyIsImRvbWFpbl9ob21lIjoic2EtYm9nb3RhLTEiLCJjYV9vY2lkIjoib2NpZDEudGVuYW5jeS5vYzEuLmFhYWFhYWFhbnBmZTVqbmFtZGdpZXMyZXdzYTZvbnl3Yms0d29vZ2RzZDVxcGVqbjRtN3A3YnU3ZncyYSIsImNsaWVudF9pZCI6IjVmODMyMmQ3NjY5ZDQ0MWJiZDYxNGFiNTIyNTAxYjA2In0"
    
    print(f"\nToken del Navegador (primeros 100 caracteres):")
    print(f"   {navegador_token[:100]}")
    
    print(f"\nAuth Token (primeros 100 caracteres):")
    print(f"   {auth_token[:100]}")
    
    print(f"\n¿Son iguales? {navegador_token.split('.')[0] == auth_token.split('.')[0]}")
    
    # Decodificar el token del navegador
    print(f"\n\nDecodificando el TOKEN DEL NAVEGADOR:")
    nav_decoded = decode_jwt(navegador_token)
    if nav_decoded:
        print(f"\nContenido:")
        print(json.dumps(nav_decoded, indent=2))

if __name__ == "__main__":
    investigate()