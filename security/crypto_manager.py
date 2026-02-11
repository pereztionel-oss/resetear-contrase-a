from cryptography.fernet import Fernet
from pathlib import Path

KEY_PATH = Path("outputs/crypto.key")

def get_cipher():
    if not KEY_PATH.exists():
        key = Fernet.generate_key()
        KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
        KEY_PATH.write_bytes(key)
    else:
        key = KEY_PATH.read_bytes()

    return Fernet(key)

def encrypt(text: str) -> str:
    cipher = get_cipher()
    return cipher.encrypt(text.encode()).decode()

def decrypt(token: str) -> str:
    cipher = get_cipher()
    return cipher.decrypt(token.encode()).decode()
