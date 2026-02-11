from security.crypto_manager import decrypt
from pathlib import Path

INPUT_FILE = Path("outputs/passwords_qa.enc")

if not INPUT_FILE.exists():
    raise Exception("No existe archivo de passwords cifradas")

print("\n🔓 PASSWORDS DESCIFRADAS:\n")

with INPUT_FILE.open() as f:
    for line in f:
        user_id, encrypted, fecha = line.strip().split("|")
        password = decrypt(encrypted)
        print(f"Usuario: {user_id}")
        print(f"Password: {password}")
        print(f"Fecha: {fecha}")
        print("-" * 40)
