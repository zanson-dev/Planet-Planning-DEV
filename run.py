from app.app import create_app
from app.config import SERVER_GATE, SERVER_PATH

app, socketio = create_app()

if __name__ == "__main__":
    socketio.run(
        app,
        host=SERVER_PATH,
        port=SERVER_GATE,
        debug=True,
        allow_unsafe_werkzeug=True,
    )

