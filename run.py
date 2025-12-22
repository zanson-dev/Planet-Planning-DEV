from .app import create_app
from .config import SERVER_GATE,SERVER_PATH
app, socketio = create_app()
if __name__ == "__main__":
    socketio.run(app, host=SERVER_PATH, port=SERVER_GATE, debug=True)
