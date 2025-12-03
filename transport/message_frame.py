"""
Stage114 – Formal Header Protocol (QSP-114)

全フレーム構造：
{
    "header": { ... },
    "payload": { ... }   ← 暗号化対象
}

ヘッダーは暗号化されないが、AES-GCMの AAD として完全保護される。
"""

import json
import socket
import time
import itertools
from typing import Dict, Any, Generator

from qsp_core.qsp_108_protocol import QSP108Ciphertext


# ==========================================================
# グローバルなシーケンス番号（0,1,2,... と増える）
# ==========================================================
_sequence_counter = itertools.count()


# ==========================================================
# ヘッダー生成
# ==========================================================
def build_header(payload_type: str, payload_length: int) -> Dict[str, Any]:
    """
    Stage114 正式ヘッダーを生成する
    """
    return {
        "protocol_version": "QSP-114",
        "cipher": "QSP-108-AES256GCM",
        "session_id": 1001,                   # デモ用固定値（将来は動的）
        "sequence": next(_sequence_counter),  # 自動で 0,1,2,3...
        "timestamp": int(time.time()),
        "payload_type": payload_type,
        "payload_length": payload_length,
    }


# ==========================================================
# フレーム送信
# ==========================================================
def send_frame(sock: socket.socket, header: Dict[str, Any], payload: Dict[str, Any]) -> None:
    """
    header と payload を合わせて1行JSONで送信
    """
    frame = {
        "header": header,
        "payload": payload,
    }
    line = json.dumps(frame, separators=(",", ":"), ensure_ascii=False) + "\n"
    sock.sendall(line.encode("utf-8"))


# ==========================================================
# フレーム受信（ジェネレータ）
# ==========================================================
def iter_frames(sock: socket.socket) -> Generator[Dict[str, Any], None, None]:
    """
    ソケットから JSON 1行ずつ読み込み、header/payload を返す
    """
    reader = sock.makefile("r", encoding="utf-8")
    for line in reader:
        line = line.strip()
        if not line:
            continue
        yield json.loads(line)


# ==========================================================
# payload(JSON) → QSP108Ciphertext に復元
# ==========================================================
def cipherdict_to_obj(payload_dict: Dict[str, Any]) -> QSP108Ciphertext:
    """
    dict形式のpayloadを QSP108Ciphertext に戻す
    """
    s = json.dumps(payload_dict, separators=(",", ":"), ensure_ascii=False)
    return QSP108Ciphertext.from_json(s)
