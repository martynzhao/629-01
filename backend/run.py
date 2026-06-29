import socket

from app import create_app
from app.services.database_service import init_database


def find_free_port(start=5000, end=5099):
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("5000-5099端口均被占用")


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        init_database()
    port = find_free_port()
    print(f"后端服务启动：http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
