import httpx
from config import settings

_TOKEN = None


# ============================================================
# AUTH
# ============================================================

class AuthManager:
    def __init__(self):
        self.base_url = settings.BASE_URL
        self.username = settings.API_USER
        self.password = settings.API_PASSWORD
        self.frontend_url = "http://149.130.184.41"

    def get_token(self) -> str:
        url = f"{self.base_url}/api/v1/token/create-token"

        payload = {
            "user": self.username,
            "password": self.password,
            "frontendUrl": self.frontend_url
        }

        response = httpx.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=httpx.Timeout(60),
            trust_env=False,
        )

        response.raise_for_status()
        body = response.json()

        if "token" in body:
            return body["token"].get("access_Token") or body["token"]

        return body.get("access_Token") or body.get("token")


def login() -> str:
    global _TOKEN
    manager = AuthManager()
    _TOKEN = manager.get_token()
    print(f"✅ Login exitoso")
    return _TOKEN


def get_token():
    global _TOKEN
    if not _TOKEN:
        login()
    return _TOKEN


# ============================================================
# PASSWORD RESET
# ============================================================

class PasswordResetManager:

    def __init__(self, auth_token: str):
        self.base_url = settings.BASE_URL
        self.timeout = httpx.Timeout(120)
        self.auth_token = auth_token

    def _auth_headers(self):
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.auth_token}"
        }

    def get_password_criteria(self):
        print("\n1️⃣ Obteniendo criterios...")

        url = f"{self.base_url}/api/v1/security/password-criteria"

        response = httpx.get(
            url,
            headers=self._auth_headers(),
            timeout=self.timeout,
            trust_env=False
        )

        response.raise_for_status()
        return response.json().get("data", {})

    def generate_password(self, criteria: dict):
        print("2️⃣ Generando contraseña...")

        url = f"{self.base_url}/api/v1/security/passwordgenerate/create"

        payload = {
            "length": criteria.get('minimumLength', 12),
            "alphabeticMinimum": criteria.get('alphabeticMinimum', 1),
            "numericMinimum": criteria.get('numericMinimum', 1),
            "specialMinimum": criteria.get('specialMinimum', 1),
            "lowercaseMinimum": criteria.get('lowercaseMinimum', 1),
            "uppercaseMinimum": criteria.get('uppercaseMinimum', 1),
        }

        response = httpx.post(
            url,
            json=payload,
            headers=self._auth_headers(),
            timeout=self.timeout,
            trust_env=False,
        )

        response.raise_for_status()
        password = response.json().get("data")
        print(f"   🔐 Nueva contraseña: {password}")
        return password
    
    def generate_client_credentials_token(self):
        print("🔐 Generando client_credentials token...")

        url = f"{self.base_url}/api/v1/token/generate-by-parameters"

        payload = {
            "scope": "urn:opc:idm:__myscopes__",
            "grantType": "client_credentials"
        }

        response = httpx.post(
            url,
            json=payload,
            headers=self._auth_headers(),
            timeout=self.timeout,
            trust_env=False,
        )

        response.raise_for_status()
        data = response.json()

        if isinstance(data.get("data"), str):
            return data["data"]

        if isinstance(data.get("data"), dict):
            return data["data"].get("access_Token") or data["data"].get("token")

        raise Exception("No se pudo obtener client_credentials token")
    
    def reset_password(self, user_id: str, password: str, reset_token: str):
        print("3️⃣ Ejecutando reset...")

        url = f"{self.base_url}/api/v1/user/reset"

        payload = {
            "userId": user_id,
            "token": reset_token,
            "password": password
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.auth_token}",
            "Origin": "http://149.130.184.41",
            "Referer": "http://149.130.184.41/"
        }

        response = httpx.post(
            url,
            json=payload,
            headers=headers,
            timeout=self.timeout,
            trust_env=False,
        )

        print("Status:", response.status_code)
        print("Response:", response.text)

        response.raise_for_status()
        return response.json()


    def execute(self, user_id: str):
        criteria = self.get_password_criteria()
        password = self.generate_password(criteria)

        reset_token = self.generate_client_credentials_token()

        response = self.reset_password(user_id, password, reset_token)

        return password, response

   
   


# ============================================================
# FUNCIÓN PÚBLICA
# ============================================================

def reset_password(user_id: str):
    token = get_token()
    manager = PasswordResetManager(token)
    return manager.execute(user_id)
