from auth.token_manager import login
from services.reset_service import reset_password


def main():
    login()

    usuarios = [
        "423f9b0d0a974679be605388f6763459"  # User ID from platform example
    ]

    for user_id in usuarios:
        reset_password(user_id)

    print("✅ Reset de contraseñas completado")


if __name__ == "__main__":
    main()
