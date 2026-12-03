"""开发模式启动入口：python run.py

生产模式请用 Waitress（见 README / start.bat）：
    waitress-serve --host 127.0.0.1 --port 8080 --call run:create_app
"""

from myflaskapp import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", False))
