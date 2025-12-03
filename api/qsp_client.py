"""
Stage114 – QSPClient (Header-aware)

- connect() / close()
- send_text()
- send_file()  (サイズによって small / large 自動切り替え)

すべてのフレームに QSP-114 ヘッダーを付与して送信する。
"""

import socket
from pathlib import Path
import time
from typing import Optional

from qsp_core.key_manager import get_demo_qkd_key
from qsp_core.qsp_108_protocol import qsp108_encrypt
from transport.message_frame import build_header, send_frame
from transport.file_small import send_small_file
from transport.file_large import send_large_file


HOST = "127.0.0.1"
PORT = 5024  # Stage114 用に 5024 番ポートを使用


class QSPClient:
    def __init__(self, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.base_key: bytes = get_demo_qkd_key()
        self.sock: Optional[socket.socket] = None

    # ---- 接続制御 ----

    def connect(self) -> None:
        if self.sock is not None:
            return
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((self.host, self.port))
        self.sock = s
        print(f"[CLIENT] Connected to {self.host}:{self.port}")

    def close(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None
        print("[CLIENT] Connection closed")

    # ---- テキスト送信 ----

    def send_text(self, message: str) -> None:
        """
        テキストメッセージを QSP-114 ヘッダー付きで送信
        """
        if self.sock is None:
            raise RuntimeError("Client is not connected")

        plaintext = message.encode("utf-8")

        # ヘッダーを生成（MSG）
        header = build_header(payload_type="MSG", payload_length=len(plaintext))

        cipher_obj = qsp108_encrypt(
            self.base_key,
            plaintext,
            role="client",
            purpose="stage114_msg",
            extra_context={
                "type": "MSG",
                "timestamp": int(time.time()),
                "header_sequence": header["sequence"],
            },
        )

        import json
        payload = json.loads(cipher_obj.to_json())

        send_frame(self.sock, header, payload)
        print(f"[CLIENT] Sent TEXT ({len(plaintext)} bytes) with header.sequence={header['sequence']}")

    # ---- ファイル送信 ----

    def send_file(self, filepath: str) -> None:
        """
        ファイルを送信する。
        - 1MB以下: small (FILE)
        - 1MB超  : big (BIG)
        """
        if self.sock is None:
            raise RuntimeError("Client is not connected")

        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"{path} が存在しません。")

        size = path.stat().st_size
        print(f"[CLIENT] Preparing to send file: {path.name} ({size} bytes)")

        if size <= 1 * 1024 * 1024:  # 1MB 以下
            send_small_file(self.sock, self.base_key, str(path))
        else:
            send_large_file(self.sock, self.base_key, str(path))
