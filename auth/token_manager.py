import httpx
from config import settings

_TOKEN = None


class AuthManager:
    """Gestiona la autenticación contra el sistema.

    ÚNICA responsabilidad: obtener token válido.
    """

    def __init__(self):
        self.base_url = settings.BASE_URL
        self.username = settings.API_USER
        self.password = settings.API_PASSWORD
        self.login_endpoint = settings.AUTH_ENDPOINT

    def get_token(self) -> str:
        """Ejecuta el login y retorna el token de sesión real."""
        payload = {"user": self.username, "password": self.password}

        response = httpx.post(
            url=f"{self.base_url}{self.login_endpoint}",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=httpx.Timeout(60),
            trust_env=False,
        )

        response.raise_for_status()
        body = response.json()

        return body["token"]["access_Token"]


def login() -> str:
    """Perform login and store token for subsequent requests.

    Returns the raw token string.
    """
    global _TOKEN
    manager = AuthManager()
    _TOKEN = manager.get_token()
    print(f"✅ Login exitoso. Token: {_TOKEN[:50]}..." if _TOKEN else "❌ No se obtuvo token")
    return _TOKEN


def get_auth_headers() -> dict:
    """Return headers with an Authorization bearer token.

    If no token is present, performs `login()` automatically.
    """
    global _TOKEN
    if not _TOKEN:
        login()
    return {"Authorization": f"Bearer {_TOKEN}", "Content-Type": "application/json"}
