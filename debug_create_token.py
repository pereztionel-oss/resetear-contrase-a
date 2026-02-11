import httpx
from config import settings
import json

def debug_login():
    """Ver exactamente qué devuelve create-token"""
    
    print("\n" + "=" * 80)
    print("🔍 DEBUGGING: /api/v1/token/create-token")
    print("=" * 80)
    
    url = f"{settings.BASE_URL}/api/v1/token/create-token"
    
    payload = {
        "user": settings.API_USER,
        "password": settings.API_PASSWORD,
        "frontendUrl": "http://149.130.184.41"
    }
    
    print(f"\n📍 URL: {url}")
    print(f"📦 Payload:")
    print(json.dumps(payload, indent=2))
    
    response = httpx.post(
        url=url,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=60,
        trust_env=False,
    )
    
    print(f"\n📊 Status: {response.status_code}")
    print(f"\n📄 Response (raw text):")
    print(response.text)
    
    print(f"\n📄 Response (JSON):")
    try:
        data = response.json()
        print(json.dumps(data, indent=2))
        
        print(f"\n🔍 Estructura:")
        print(f"   Type: {type(data)}")
        print(f"   Keys: {data.keys() if isinstance(data, dict) else 'N/A'}")
        
        if isinstance(data, dict):
            for key in data:
                value = data[key]
                print(f"   - {key}: {type(value).__name__}")
                if isinstance(value, dict):
                    print(f"      Keys: {value.keys()}")
                    for subkey in value:
                        print(f"      - {subkey}: {type(value[subkey]).__name__}")
                elif isinstance(value, str):
                    print(f"      Value (primeros 100 chars): {str(value)[:100]}")
    except:
        print("No es JSON válido")

if __name__ == "__main__":
    debug_login()