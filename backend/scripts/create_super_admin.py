"""
Create the first Super Admin account.
Run once: uv run python -m scripts.create_super_admin
"""

import asyncio
from getpass import getpass

from sqlalchemy import select
from learnright_backend.db.session import AsyncSessionLocal
from learnright_backend.db.models.user import User, UserRole, ApprovalStatus
from learnright_backend.core.security import hash_password


async def create_super_admin():
    print("=== Create Super Admin ===\n")

    full_name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()
    password = getpass("Password: ")
    password2 = getpass("Confirm password: ")

    if password != password2:
        print("Passwords do not match.")
        return

    if len(password) < 8:
        print("Password must be at least 8 characters.")
        return

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            print("Email already exists.")
            return

        # Optional: prevent multiple super admins
        result = await db.execute(select(User).where(User.role == UserRole.SUPER_ADMIN))
        if result.scalar_one_or_none():
            print("A Super Admin already exists.")
            return

        user = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.SUPER_ADMIN,
            approval_status=ApprovalStatus.APPROVED,
            is_email_verified=True,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        print(f"\nSuper Admin created successfully!")
        print(f"ID: {user.id}")
        print(f"Email: {user.email}")


if __name__ == "__main__":
    asyncio.run(create_super_admin())