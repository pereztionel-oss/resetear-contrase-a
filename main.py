from auth.token_manager import login, reset_password
from security.crypto_manager import encrypt
from pathlib import Path
from datetime import datetime


OUTPUT_FILE = Path("outputs/passwords_qa.enc")


def process_password_reset(user_id: str):
    """Procesar reset de contraseña para un usuario.
    
    Args:
        user_id: ID del usuario
    
    Returns:
        bool: True si fue exitoso, False en caso contrario
    """
    try:
        print(f"\n{'=' * 80}")
        print(f"🔄 Procesando usuario: {user_id}")
        print(f"{'=' * 80}")
        
        # Ejecutar el reset (obtiene password y response)
        password, response = reset_password(user_id)
        
        # Guardar en archivo de salida
        OUTPUT_FILE.parent.mkdir(exist_ok=True)
        with OUTPUT_FILE.open("a") as f:
            f.write(f"{user_id}|{encrypt(password)}|{datetime.now()}\n")
        
        print(f"\n✅ Usuario {user_id} procesado correctamente")
        print(f"   📁 Contraseña guardada en {OUTPUT_FILE}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error procesando usuario {user_id}: {str(e)}")
        return False


def main():
    """Función principal."""
    print("\n" + "=" * 80)
    print("🚀 SISTEMA DE RESET DE CONTRASEÑAS")
    print("=" * 80)
    
    # 1. Login (si es necesario para otras operaciones)
    print("\n📍 Paso 1: Autenticación")
    try:
        login()
    except Exception as e:
        print(f"⚠️  Login: {str(e)}")
        # No es crítico si falla, reset_password() es independiente
    
    # 2. Lista de usuarios a resetear
    usuarios = [
        "423f9b0d0a974679be605388f6763459"  # User ID from platform example
    ]
    
    # 3. Procesar cada usuario
    print(f"\n📍 Paso 2: Reset de {len(usuarios)} usuario(s)")
    
    resultados = {
        "exitosos": 0,
        "fallidos": 0,
        "usuarios": []
    }
    
    for user_id in usuarios:
        success = process_password_reset(user_id)
        
        if success:
            resultados["exitosos"] += 1
            resultados["usuarios"].append({
                "user_id": user_id,
                "status": "✅ Exitoso"
            })
        else:
            resultados["fallidos"] += 1
            resultados["usuarios"].append({
                "user_id": user_id,
                "status": "❌ Fallido"
            })
    
    # 4. Resumen final
    print(f"\n{'=' * 80}")
    print("📊 RESUMEN FINAL")
    print(f"{'=' * 80}")
    print(f"✅ Exitosos: {resultados['exitosos']}")
    print(f"❌ Fallidos: {resultados['fallidos']}")
    print(f"📁 Archivo de salida: {OUTPUT_FILE}")
    
    for usuario in resultados["usuarios"]:
        print(f"   {usuario['status']} - {usuario['user_id']}")
    
    print(f"{'=' * 80}")
    
    # Retornar código de salida
    return 0 if resultados["fallidos"] == 0 else 1


if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)