from getpass import getpass
from sqlalchemy.exc import IntegrityError
from backend.core.database import SessionLocal
from backend.security.users import create_user, ROLE_ADMIN

def main():
    email = input("Email: ").strip()
    role = input("Role (admin/user) [admin]: ").strip() or ROLE_ADMIN
    password = getpass("Password (minimum 15 characters): ")
    if password != getpass("Confirm password: "):
        print("Passwords do not match.")
        return 1
    db = SessionLocal()
    try:
        user = create_user(db, email, password, role=role)
        db.commit()
        print(f"Created account {user.id} ({user.role})")
        return 0
    except (ValueError, IntegrityError):
        db.rollback()
        print("Account creation failed: check email, password, role and duplicates.")
        return 1
    finally:
        db.close()

if __name__ == "__main__":
    raise SystemExit(main())
