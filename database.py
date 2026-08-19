"""
database.py
A tiny in-memory data store standing in for a real database, plus password hashing.
Swap this module out for SQLAlchemy/Postgres etc. without touching the routes,
since main.py only talks to the functions defined here.
"""

import hashlib
import hmac
import os
from typing import Dict, Optional

# ---------- "Tables" (in-memory) ----------

users_db: Dict[str, dict] = {}       # username -> {"username", "hashed_password"}
items_db: Dict[int, dict] = {}       # id -> item dict
_next_item_id = 1


# ---------- Password hashing (PBKDF2, stdlib only) ----------

def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return salt.hex() + ":" + digest.hex()


def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split(":")
    salt = bytes.fromhex(salt_hex)
    expected = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return hmac.compare_digest(expected.hex(), digest_hex)


# ---------- User operations ----------

def create_user(username: str, password: str) -> dict:
    if username in users_db:
        raise ValueError("Username already registered")
    user = {"username": username, "hashed_password": hash_password(password)}
    users_db[username] = user
    return user


def get_user(username: str) -> Optional[dict]:
    return users_db.get(username)


def authenticate_user(username: str, password: str) -> Optional[dict]:
    user = get_user(username)
    if user and verify_password(password, user["hashed_password"]):
        return user
    return None


# ---------- Item operations ----------

def create_item(data: dict, owner: str) -> dict:
    global _next_item_id
    item = {"id": _next_item_id, "owner": owner, **data}
    items_db[_next_item_id] = item
    _next_item_id += 1
    return item


def get_item(item_id: int) -> Optional[dict]:
    return items_db.get(item_id)


def list_items() -> list:
    return list(items_db.values())


def update_item(item_id: int, data: dict) -> Optional[dict]:
    item = items_db.get(item_id)
    if item is None:
        return None
    item.update({k: v for k, v in data.items() if v is not None})
    return item


def delete_item(item_id: int) -> bool:
    return items_db.pop(item_id, None) is not None
