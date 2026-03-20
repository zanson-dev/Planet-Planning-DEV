from app.app import create_app

app, socketio = create_app()

if __name__ == "__main__":
    socketio.run(
        app,
        host=app.config["SERVER_PATH"],
        port=app.config["SERVER_GATE"],
        debug=app.config["DEBUG"],
        allow_unsafe_werkzeug=app.config["ALLOW_UNSAFE_WERKZEUG"],
    )
