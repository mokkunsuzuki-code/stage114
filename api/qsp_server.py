"""
Stage114 – QSPServer (Header-aware)

- run() を呼ぶと、QSP-114 ヘッダー付きフレームを受信して:
    - MSG  -> テキストとして表示
    - FILE -> 小容量ファイルとして保存
    - BIG  -> 大容量ファイルとして追記保存
"""

import socket
from pathlib import Path
from typing import Dict, Any

from qsp_core.key_manager import get_demo_qkd_key
from qsp_core.qsp_108_protocol import qsp108_decrypt
from transport.message_frame import iter_frames, cipherdict_to_obj
from transport.file_small import handle_small_file_frame
from transport.file_large import handle_big_file_frame


HOST = "127.0.0.1"
PORT = 5024  # Stage114 用ポート


class QSPServer:
    def __init__(self, host: str = HOST, port: int = PORT):
        self.host = host
        self.port = port
        self.base_key: bytes = get_demo_qkd_key()
        self.recv_dir = Path("received_stage114")
        self.recv_dir.mkdir(exist_ok=True)

    def run(self) -> None:
        """
        単一クライアント向けの簡易サーバ (デモ用)
        """
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((self.host, self.port))
            s.listen(1)
            print(f"[SERVER] Stage114 server started on {self.host}:{self.port}")
            print("[SERVER] Waiting for client...")

            conn, addr = s.accept()
            with conn:
                print(f"[SERVER] Client connected: {addr}")
                self._handle_connection(conn)

            print("[SERVER] Connection closed. Server shutdown.")

    def _handle_connection(self, conn: socket.socket) -> None:
        for frame in iter_frames(conn):
            header = frame.get("header", {})
            payload = frame.get("payload", {})
            payload_type = header.get("payload_type")

            if payload_type == "MSG":
                self._handle_msg(header, payload)
            elif payload_type == "FILE":
                self._handle_small_file(header, payload)
            elif payload_type == "BIG":
                self._handle_big_file(header, payload)
            else:
                print(f"[SERVER] Unknown payload_type: {payload_type}")

    # ---- MSG ----

    def _handle_msg(self, header: Dict[str, Any], payload: Dict[str, Any]) -> None:
        cipher_obj = cipherdict_to_obj(payload)
        plaintext = qsp108_decrypt(self.base_key, cipher_obj)
        text = plaintext.decode("utf-8", errors="replace")

        print(
            f"[SERVER] Received TEXT (seq={header.get('sequence')}, "
            f"len={header.get('payload_length')}): {text}"
        )

    # ---- FILE (小容量) ----

    def _handle_small_file(self, header: Dict[str, Any], payload: Dict[str, Any]) -> None:
        frame = {
            "header": header,
            "payload": payload,
        }
        handle_small_file_frame(self.base_key, frame, self.recv_dir)

    # ---- BIG (大容量チャンク) ----

    def _handle_big_file(self, header: Dict[str, Any], payload: Dict[str, Any]) -> None:
        frame = {
            "header": header,
            "payload": payload,
        }
        handle_big_file_frame(self.base_key, frame, self.recv_dir)
