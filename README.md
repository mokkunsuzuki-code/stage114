# Stage114 – QSP-114 Formal Protocol Header

## 概要
Stage114 では、量子安全通信フレームワーク QSP を  
**正式なプロトコル構造（Formal Protocol）へ進化させました。**

主な変更点：
- QSP-114 ヘッダー仕様の導入  
- ヘッダーは平文で送信し、AES-GCM の AAD として改ざん検知  
- シーケンス番号による順序保証  
- payload_type によるデータ種別管理  
- QSP-108 暗号コアとの完全統合  
- 小容量/大容量ファイル送信の動作確認済み

---

## 🔐 QSP-114 Header Format

```jsonc
{
  "protocol_version": "QSP-114",
  "cipher": "QSP-108-AES256GCM",
  "session_id": 1001,
  "sequence": 0,
  "timestamp": 1735920000,
  "payload_type": "MSG | FILE | BIG | CONTROL",
  "payload_length": 1234
}
ヘッダーは AES-256-GCM の AAD として扱い、
改ざんされると復号に失敗します。

📁 フォルダ構成
コードをコピーする
stage114/
 ├── api/
 │     ├── qsp_client.py
 │     └── qsp_server.py
 ├── qsp_core/
 │     └── qsp_108_protocol.py
 ├── transport/
 │     └── message_frame.py
 ├── run_client114.py
 ├── run_server114.py
 ├── sample_message.txt
 ├── README.md
 └── SPEC_114.md
▶️ 実行方法
1. サーバーを起動
bash
コードをコピーする
python3 run_server114.py
2. 別ターミナルでクライアントを起動
bash
コードをコピーする
python3 run_client114.py
🧪 動作確認済み内容
小容量テキスト送信

10MB 大容量バイナリのチャンク送信

ヘッダー＋ペイロードの完全対応

AAD によるヘッダー改ざん検知

シーケンス番号と payload_type の適切な処理

📝 ライセンス
MIT License © 2025 Motohiro Suzuki