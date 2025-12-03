# run_client114.py
"""
Stage114 クライアント実行スクリプト

デモ内容:
 1. テキストメッセージ送信
 2. 小さいテキストファイル送信 (sample_message114.txt)
 3. 大きいファイル送信 (big_test114.bin があれば)
"""

from api.qsp_client import QSPClient
from pathlib import Path
import subprocess


def ensure_sample_files():
    sample_txt = Path("sample_message114.txt")
    if not sample_txt.exists():
        sample_txt.write_text("これは Stage114 (QSP-114) のテストメッセージです。\n", encoding="utf-8")
        print("[CLIENT] Created sample_message114.txt")

    big_bin = Path("big_test114.bin")
    if not big_bin.exists():
        try:
            print("[CLIENT] Creating 10MB big_test114.bin ...")
            subprocess.run(
                ["dd", "if=/dev/urandom", "of=big_test114.bin", "bs=1m", "count=10"],
                check=True,
            )
        except Exception as e:
            print(f"[CLIENT] Could not create big_test114.bin automatically: {e}")
            print("         必要なら手動で作成してください。")


def main():
    ensure_sample_files()

    client = QSPClient()
    client.connect()

    # 1. テキスト送信
    client.send_text("こんにちは、これは Stage114 (QSP-114) の統合プロトコルテストです。")

    # 2. 小さいテキストファイル送信
    client.send_file("sample_message114.txt")

    # 3. 大きいファイル送信（存在すれば）
    if Path("big_test114.bin").exists():
        client.send_file("big_test114.bin")
    else:
        print("[CLIENT] big_test114.bin が無いので、大容量ファイル送信はスキップしました。")

    client.close()


if __name__ == "__main__":
    main()
