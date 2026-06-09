import os

from piclira_drive import create_app

os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")

app = create_app()


if __name__ == "__main__":
    app.run(host=app.config["APP_HOST"], port=app.config["APP_PORT"], debug=True)
