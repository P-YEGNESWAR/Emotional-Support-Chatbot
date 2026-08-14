from flask import Flask, jsonify, send_from_directory

from auth import auth_bp
from chat import chat_bp
from config import SECRET_KEY
from database import init_db


app = Flask(__name__, static_folder="../frontend", static_url_path="")
app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

init_db()

app.register_blueprint(auth_bp, url_prefix="/api")
app.register_blueprint(chat_bp, url_prefix="/api")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True)
