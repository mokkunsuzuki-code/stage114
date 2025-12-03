# run_server114.py
from api.qsp_server import QSPServer


def main():
    server = QSPServer()
    server.run()


if __name__ == "__main__":
    main()
