from flask import Blueprint, jsonify, request, session

from database import get_connection
from emotion import detect_emotion
from responses import generate_reply


chat_bp = Blueprint("chat", __name__)


def require_user():
    user_id = session.get("user_id")
    if not user_id:
        return None, (jsonify({"error": "Authentication required."}), 401)
    return user_id, None


@chat_bp.post("/chat")
def chat():
    user_id, error_response = require_user()
    if error_response:
        return error_response

    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Message is required."}), 400

    emotion = detect_emotion(message)
    reply = generate_reply(message, emotion)

    with get_connection() as connection:
        row = connection.execute(
            """
            INSERT INTO chats (user_id, user_message, bot_response, emotion)
            VALUES (?, ?, ?, ?)
            RETURNING id, timestamp
            """,
            (user_id, message, reply, emotion),
        ).fetchone()

    return jsonify(
        {
            "id": row["id"],
            "reply": reply,
            "emotion": emotion,
            "timestamp": row["timestamp"],
        }
    )


@chat_bp.get("/history")
def history():
    user_id, error_response = require_user()
    if error_response:
        return error_response

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, user_message, bot_response, emotion, timestamp
            FROM chats
            WHERE user_id = ?
            ORDER BY timestamp ASC, id ASC
            """,
            (user_id,),
        ).fetchall()

    messages = [
        {
            "id": row["id"],
            "user_message": row["user_message"],
            "bot_response": row["bot_response"],
            "emotion": row["emotion"],
            "timestamp": row["timestamp"],
        }
        for row in rows
    ]

    return jsonify({"messages": messages})
