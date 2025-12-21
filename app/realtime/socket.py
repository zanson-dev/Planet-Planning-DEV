import sqlite3

from flask_socketio import SocketIO, emit

from config import DB_FILE

# socketio instance (use threading for broad compatibility)
socketio = SocketIO(cors_allowed_origins="*", async_mode="threading")


def init_socket(app):
    socketio.init_app(app)

    @socketio.on("connect")
    def on_connect():
        print("[Socket] Client connected")

    @socketio.on("disconnect")
    def on_disconnect():
        print("[Socket] Client disconnected")

    return socketio
