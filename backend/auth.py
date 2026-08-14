from datetime import datetime

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/signup")
def signup():
    payload = request.get_json(silent=True) or {}
    username = (payload.get("username") or "").strip()
    password = payload.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    with get_connection() as connection:
        existing_user = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if existing_user:
            return jsonify({"error": "Username already exists."}), 409

        cursor = connection.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            """,
            (username, generate_password_hash(password)),
        )
        user_id = cursor.lastrowid

    session["user_id"] = user_id
    session["username"] = username
    return jsonify({"message": "Signup successful.", "user": {"id": user_id, "username": username}}), 201


@auth_bp.post("/guest")
def guest():
    guest_name = f"Guest-{datetime.now().strftime('%H%M%S')}"
    placeholder_password = generate_password_hash("guest-session-only")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
            """,
            (guest_name, placeholder_password),
        )
        user_id = cursor.lastrowid

    session["user_id"] = user_id
    session["username"] = guest_name
    return jsonify(
        {
            "message": "Guest session ready.",
            "user": {"id": user_id, "username": guest_name, "guest": True},
        }
    ), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = (payload.get("username") or "").strip()
    password = payload.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    with get_connection() as connection:
        user = connection.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({"message": "Login successful.", "user": {"id": user["id"], "username": user["username"]}})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."})


@auth_bp.get("/session")
def get_session():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"authenticated": False})
    return jsonify(
        {
            "authenticated": True,
            "user": {
                "id": user_id,
                "username": session.get("username", ""),
            },
        }
    )
