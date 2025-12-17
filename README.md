# さくらのAI チャットアシスタント

さくらのAI APIを使用した対話型チャットアプリケーションです。Streamlit、LangChain、LangGraphを使用して構築されています。

## 機能

- さくらのAI (gpt-oss-120b) との対話型チャット
- チャット履歴の保持
- Temperature と Max Tokens の調整可能
- シンプルで使いやすいUI
- **MCP Server統合**: CData Connect AIツールとの連携（オプション）
  - StreambleHTTP経由でリモートMCPサーバーに接続
  - AIが必要に応じて自動的にツールを呼び出し

## 技術スタック

- **Python 3.8+**
- **Streamlit**: UIフレームワーク
- **LangChain / LangGraph**: さくらのAI API連携、Agent機能
- **MCP (Model Context Protocol)**: 外部ツール統合
- **python-dotenv**: 環境変数管理

## セットアップ手順

### 1. リポジトリのクローン（または作業ディレクトリへ移動）

```bash
cd c:\Users\KazuyaSugimoto\OneDrive - CData Software\Work\Projects\SakuraAIStreamlit
```

### 2. 仮想環境のアクティベート

#### Windows (PowerShell)
```bash
.\venv\Scripts\Activate.ps1
```

#### Windows (Command Prompt)
```bash
.\venv\Scripts\activate.bat
```

#### macOS / Linux
```bash
source venv/bin/activate
```

### 3. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

`.env`ファイルは既に作成されています。必要に応じて以下の内容を確認・編集してください：

```env
# さくらのAI設定
SAKURA_AI_TOKEN=your-access-token
SAKURA_AI_MODEL=gpt-oss-120b
SAKURA_AI_BASE_URL=https://api.ai.sakura.ad.jp/v1

# MCP Server設定（オプション）
MCP_USERNAME=your-username-here
MCP_PASSWORD=your-password-here
MCP_ENABLED=false
```

#### MCP Toolsを有効化する場合（オプション）

MCP設定は**JSONファイル**と**環境変数**の組み合わせで管理されます：

1. **MCP設定ファイルを作成**
   ```bash
   cp mcp_config.sample.json mcp_config.json
   ```

2. **mcp_config.jsonを編集**（必要に応じて）
   ```json
   {
     "servers": {
       "cdata": {
         "url": "https://mcp.cloud.cdata.com/mcp",
         "transport": "streamable_http",
         "description": "CData Connect AI"
       }
     }
   }
   ```

   複数のMCPサーバーを追加できます：
   ```json
   {
     "servers": {
       "cdata": {
         "url": "https://mcp.cloud.cdata.com/mcp",
         "transport": "streamable_http",
         "description": "CData Connect AI"
       },
       "another-server": {
         "url": "https://another-mcp-server.com/mcp",
         "transport": "streamable_http",
         "description": "Another MCP Server"
       }
     }
   }
   ```

3. **.envファイルで認証情報を設定**
   ```env
   MCP_USERNAME=your-username-here
   MCP_PASSWORD=your-password-here
   MCP_ENABLED=true
   ```

4. **アプリケーションを再起動**

### 5. アプリケーションの起動

```bash
streamlit run app.py
```

ブラウザが自動的に開き、`http://localhost:8501` でアプリケーションにアクセスできます。

## 使い方

1. アプリケーションが起動したら、画面下部のチャット入力欄にメッセージを入力します
2. Enterキーを押すか、送信ボタンをクリックして送信します
3. さくらのAIからの応答を待ちます
4. サイドバーから Temperature や Max Tokens を調整できます
5. 「チャット履歴をクリア」ボタンで会話をリセットできます

### MCP Toolsが有効な場合

- サイドバーに利用可能なツールの一覧が表示されます
- AIは質問に答えるために必要に応じて自動的にツールを呼び出します
- 例: データベースクエリ、API呼び出し、データ変換など

## プロジェクト構造

```
SakuraAIStreamlit/
├── venv/                      # Python仮想環境
├── app.py                     # メインアプリケーション
├── mcp_client.py              # MCP Server統合モジュール
├── mcp_config.json            # MCP設定ファイル（各自作成、gitignore対象）
├── mcp_config.sample.json     # MCP設定のサンプル
├── requirements.txt           # 依存パッケージリスト
├── .env                       # 環境変数（APIトークンなど）
├── .gitignore                 # Git除外設定
└── README.md                 # このファイル
```

## 設定可能なパラメータ

### Temperature
- 範囲: 0.0 - 2.0
- デフォルト: 0.7
- 説明: 値が高いほど創造的だがランダムな応答、低いほど一貫性のある応答

### Max Tokens
- 範囲: 100 - 4000
- デフォルト: 1000
- 説明: AIの応答の最大トークン数

## トラブルシューティング

### モジュールが見つからないエラー
仮想環境がアクティベートされているか確認し、依存パッケージを再インストールしてください：
```bash
pip install -r requirements.txt
```

### API接続エラー
`.env`ファイルのアクセストークンとAPIエンドポイントが正しいか確認してください。

### MCP Tools接続エラー
1. `mcp_config.json`が正しく設定されているか確認
2. ネットワーク接続を確認
3. サイドバーでMCP Toolsのステータスを確認

### MCP Toolsが表示されない
1. `.env`で`MCP_ENABLED=true`に設定されているか確認
2. アプリケーションを再起動
3. ターミナルにエラーメッセージが表示されていないか確認

### ポート8501が使用中
別のポートでアプリケーションを起動できます：
```bash
streamlit run app.py --server.port 8502
```

## 参考リンク

- [さくらのAI APIドキュメント](https://manual.sakura.ad.jp/api/cloud/ai-engine/inference.html)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [LangChain Documentation](https://python.langchain.com/)
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- [CData Connect Cloud](https://cloud.cdata.com/)
