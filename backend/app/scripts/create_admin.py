import argparse
from ..db import SessionLocal
from ..models import User
from ..security import hash_password


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == args.email).first()
        if user:
            user.is_admin = True
            user.password_hash = hash_password(args.password)
            db.commit()
            print("Updated existing user to admin.")
            return
        user = User(email=args.email, password_hash=hash_password(args.password), is_admin=True)
        db.add(user)
        db.commit()
        print("Admin user created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()


