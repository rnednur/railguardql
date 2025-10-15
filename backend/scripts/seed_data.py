#!/usr/bin/env python3
"""Seed script to populate the database with sample data."""

import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.db.base import SessionLocal
from app.models.user import User, UserRole
from app.models.catalog import Catalog, SQLDialect
from app.core.security import get_password_hash


def seed_users(db):
    """Seed sample users."""
    print("Seeding users...")
    
    users_data = [
        {
            "email": "admin@railguardql.com",
            "name": "Admin User",
            "password": "admin123",
            "role": UserRole.ADMIN,
        },
        {
            "email": "approver@railguardql.com",
            "name": "Approver User",
            "password": "approver123",
            "role": UserRole.APPROVER,
        },
        {
            "email": "contributor@railguardql.com",
            "name": "Contributor User",
            "password": "contributor123",
            "role": UserRole.CONTRIBUTOR,
        },
        {
            "email": "viewer@railguardql.com",
            "name": "Viewer User",
            "password": "viewer123",
            "role": UserRole.VIEWER,
        },
    ]
    
    for user_data in users_data:
        # Check if user already exists
        existing = db.query(User).filter_by(email=user_data["email"]).first()
        if existing:
            print(f"  - User {user_data['email']} already exists, skipping")
            continue
        
        user = User(
            email=user_data["email"],
            name=user_data["name"],
            hashed_password=get_password_hash(user_data["password"]),
            role=user_data["role"],
            is_active=True,
        )
        db.add(user)
        print(f"  - Created user: {user_data['email']} (role: {user_data['role'].value})")
    
    db.commit()
    print("Users seeded successfully!")


def seed_catalogs(db):
    """Seed sample catalogs."""
    print("\nSeeding catalogs...")
    
    # Sample e-commerce database schema
    ecommerce_schema = {
        "tables": [
            {
                "name": "users",
                "columns": [
                    {"name": "id", "type": "INTEGER", "primary_key": True},
                    {"name": "email", "type": "VARCHAR(255)", "nullable": False},
                    {"name": "name", "type": "VARCHAR(255)", "nullable": False},
                    {"name": "created_at", "type": "TIMESTAMP", "nullable": False},
                ],
            },
            {
                "name": "products",
                "columns": [
                    {"name": "id", "type": "INTEGER", "primary_key": True},
                    {"name": "name", "type": "VARCHAR(255)", "nullable": False},
                    {"name": "description", "type": "TEXT"},
                    {"name": "price", "type": "DECIMAL(10,2)", "nullable": False},
                    {"name": "category", "type": "VARCHAR(100)"},
                    {"name": "stock", "type": "INTEGER", "nullable": False},
                    {"name": "created_at", "type": "TIMESTAMP", "nullable": False},
                ],
            },
            {
                "name": "orders",
                "columns": [
                    {"name": "id", "type": "INTEGER", "primary_key": True},
                    {"name": "user_id", "type": "INTEGER", "foreign_key": "users.id"},
                    {"name": "total_amount", "type": "DECIMAL(10,2)", "nullable": False},
                    {"name": "status", "type": "VARCHAR(50)", "nullable": False},
                    {"name": "created_at", "type": "TIMESTAMP", "nullable": False},
                ],
            },
            {
                "name": "order_items",
                "columns": [
                    {"name": "id", "type": "INTEGER", "primary_key": True},
                    {"name": "order_id", "type": "INTEGER", "foreign_key": "orders.id"},
                    {"name": "product_id", "type": "INTEGER", "foreign_key": "products.id"},
                    {"name": "quantity", "type": "INTEGER", "nullable": False},
                    {"name": "price", "type": "DECIMAL(10,2)", "nullable": False},
                ],
            },
        ]
    }
    
    catalogs_data = [
        {
            "name": "E-Commerce DB",
            "description": "Sample e-commerce database with users, products, and orders",
            "dialect": SQLDialect.POSTGRESQL,
            "schema_json": ecommerce_schema,
        },
    ]
    
    for catalog_data in catalogs_data:
        # Check if catalog already exists
        existing = db.query(Catalog).filter_by(name=catalog_data["name"]).first()
        if existing:
            print(f"  - Catalog '{catalog_data['name']}' already exists, skipping")
            continue
        
        catalog = Catalog(**catalog_data)
        db.add(catalog)
        print(f"  - Created catalog: {catalog_data['name']}")
    
    db.commit()
    print("Catalogs seeded successfully!")


def main():
    """Main seeding function."""
    print("=" * 50)
    print("Starting database seeding...")
    print("=" * 50)
    
    db = SessionLocal()
    try:
        seed_users(db)
        seed_catalogs(db)
        
        print("\n" + "=" * 50)
        print("Database seeding completed successfully!")
        print("=" * 50)
        print("\nSample credentials:")
        print("  Admin:       admin@railguardql.com / admin123")
        print("  Approver:    approver@railguardql.com / approver123")
        print("  Contributor: contributor@railguardql.com / contributor123")
        print("  Viewer:      viewer@railguardql.com / viewer123")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

