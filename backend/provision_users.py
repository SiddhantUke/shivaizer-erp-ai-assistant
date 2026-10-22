from sqlalchemy import text

from app.db import AppSession
from app.security import hash_password

DEMO_PASSWORDS = {
    "admin_a": "AdminA@123",
    "sales_a": "SalesA@123",
    "purchase_a": "PurchaseA@123",
    "manager_a": "ManagerA@123",
    "admin_b": "AdminB@123",
    "sales_b": "SalesB@123",
}


def main():
    with AppSession() as session:
        for username, plain_password in DEMO_PASSWORDS.items():
            result = session.execute(
                text(
                    "UPDATE app_users SET password_hash = :password_hash "
                    "WHERE username = :username"
                ),
                {
                    "password_hash": hash_password(plain_password),
                    "username": username,
                },
            )
            print(username, "updated" if result.rowcount == 1 else "NOT FOUND")
        session.commit()
    print("Provisioning complete")


if __name__ == "__main__":
    main()
