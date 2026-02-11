"""
Última prueba: El API necesita AMBOS - campos en la raíz Y un campo dto.
Basado en el error, parece que 'dto' debe ser el objeto ParamsGeneratePasswordDto completo.
"""

import httpx
from config import settings
import json

def final_test():
    # Login
    print("=" * 80)
    print("PRUEBA FINAL - ESTRUCTURA CORRECTA")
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
    
    print(f"✅ Token obtenido")
    
    # Obtener criterios y generar contraseña
    criteria_url = f"{settings.BASE_URL}/api/v1/security/password-criteria"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    response = httpx.get(criteria_url, headers=headers, timeout=httpx.Timeout(60), trust_env=False)
    response.raise_for_status()
    criteria_data = response.json()
    criteria = criteria_data.get('data', {})
    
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
    
    user_id = "423f9b0d0a974679be605388f6763459"
    reset_url = f"{settings.BASE_URL}/api/v1/user/reset"
    headers_with_auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # NUEVA ESTRUCTURA: Basándome en el nombre ParamsGeneratePasswordDto
    # Parece que necesita TODOS los parámetros de generación + userId
    print("\n" + "=" * 80)
    print("🔬 TEST FINAL: Estructura completa con parámetros de generación")
    print("=" * 80)
    
    # El 'dto' probablemente necesita los MISMOS parámetros que se usaron para generar la contraseña
    payload = {
        "userId": user_id,
        "password": password,
        "token": token,
        "dto": {
            "length": criteria.get('minimumLength', 12),
            "alphabeticMinimum": criteria.get('alphabeticMinimum', 10),
            "numericMinimum": criteria.get('numericMinimum', 1),
            "specialMinimum": criteria.get('specialMinimum', 1),
            "lowercaseMinimum": criteria.get('lowercaseMinimum', 1),
            "uppercaseMinimum": criteria.get('uppercaseMinimum', 1),
        }
    }
    
    print(f"Payload:")
    print(json.dumps(payload, indent=2))
    
    try:
        response = httpx.post(reset_url, json=payload, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"\n✅ Status: {response.status_code}")
        print(f"✅ Response: {response.text}")
        
        if response.status_code == 200:
            print("\n🎉🎉🎉 ¡ÉXITO! ¡CONTRASEÑA RESETEADA!")
            return True
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
    
    # Si falló, probar variaciones
    print("\n" + "=" * 80)
    print("Probando variación: dto con TODOS los campos incluyendo userId, password, token")
    print("=" * 80)
    
    payload2 = {
        "userId": user_id,
        "password": password,
        "token": token,
        "dto": {
            "userId": user_id,
            "password": password,
            "token": token,
            "length": criteria.get('minimumLength', 12),
            "alphabeticMinimum": criteria.get('alphabeticMinimum', 10),
            "numericMinimum": criteria.get('numericMinimum', 1),
            "specialMinimum": criteria.get('specialMinimum', 1),
            "lowercaseMinimum": criteria.get('lowercaseMinimum', 1),
            "uppercaseMinimum": criteria.get('uppercaseMinimum', 1),
        }
    }
    
    print(f"Payload 2:")
    print(json.dumps(payload2, indent=2))
    
    try:
        response = httpx.post(reset_url, json=payload2, headers=headers_with_auth, timeout=httpx.Timeout(60), trust_env=False)
        print(f"\n✅ Status: {response.status_code}")
        print(f"✅ Response: {response.text}")
        
        if response.status_code == 200:
            print("\n🎉🎉🎉 ¡ÉXITO! ¡CONTRASEÑA RESETEADA!")
            return True
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
    
    return False


if __name__ == "__main__":
    final_test()