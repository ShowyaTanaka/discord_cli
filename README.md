# discord_cli

`discord.py` を使って Discord へ投稿、ギルド取得、チャンネル取得、チャンネル内メッセージ閲覧、各種 ID 確認を行う CLI ツールです。出力はすべて JSON です。

詳細設計とコマンド仕様は [docs/design.md](/Users/noellight/discord_cli/docs/design.md) にまとめています。

## セットアップ

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp profile.json.example profile.json
```

`profile.json` で Bot ごとの設定をプロファイルとして管理できます。`default` プロファイルを編集するか、`--profile` で使用するプロファイルを指定してください。

```bash
discord-cli --profile work guilds
discord-cli --profile-file-name /path/to/profile.json --profile work messages
```

設定ファイルの形式は次のとおりです。各プロファイルには `DISCORD_BOT_TOKEN` が必須で、ID と取得件数は任意です。`ALLOWED_OPERATIONS` にはプロファイルで許可する CRUD 操作を指定します。

```json
{
  "profiles": {
    "default": {
      "DISCORD_BOT_TOKEN": "your-bot-token",
      "DEFAULT_GUILD_ID": 123456789012345678,
      "DEFAULT_CHANNEL_ID": 123456789012345678,
      "MESSAGE_FETCH_LIMIT": 20,
      "ALLOWED_OPERATIONS": ["read", "create"]
    }
  }
}
```

`ALLOWED_OPERATIONS` に指定できる値は `create`、`read`、`update`、`delete` です。現在のコマンドは以下に分類されます。プロファイルで許可されていない分類のコマンドは、Discord へログインする前に拒否されます。

| 操作 | コマンド |
| --- | --- |
| `read` | `guilds`, `channels`, `messages`, `message` |
| `create` | `post`, `create-channel`, `create-thread` |
| `update` / `delete` | 将来追加する更新・削除コマンド用 |

`ALLOWED_OPERATIONS` を省略した既存プロファイルは、後方互換性のため全 CRUD 操作を許可します。空配列 `[]` を指定するとすべての操作を拒否します。

設定ファイルを置かない場合は、従来どおり `.env` または環境変数から読み込みます。`DISCORD_CLI_PROFILE` を設定すると `--profile` の既定値を変更できます。

## 使い方

```bash
discord-cli guilds
discord-cli channels --guild-id 123456789012345678
discord-cli messages --channel-id 123456789012345678 --limit 30
discord-cli message --channel-id 123456789012345678 --message-id 123456789012345678
discord-cli post --channel-id 123456789012345678 --message "hello from discord.py"
discord-cli create-channel --guild-id 123456789012345678 --name "ops-log"
discord-cli create-thread --channel-id 123456789012345678 --name "investigation" --private
```

`messages` は100件ごとに2秒待機してから次の履歴ページを取得します。大きな件数の取得時に Discord API へのリクエストが集中することを防ぐためです。

`python -m discord_cli ...` でも同じように実行できます。

出力例:

```json
{
  "guilds": [
    {
      "guild_id": 123456789012345678,
      "name": "example",
      "owner_id": 234567890123456789,
      "member_count": 42
    }
  ]
}
```

`message` と `messages` のレスポンスでは、投稿者情報は `author` オブジェクトで返します。

`create-channel` は text channel を作成し、`create-thread` は text/forum channel で thread を作成します。

## 注意点

- メッセージ内容を読むには Bot 側で `MESSAGE CONTENT INTENT` が必要です。
- Bot を対象ギルドへ招待し、対象チャンネルを閲覧・送信できる権限を付与してください。
- この CLI は常駐せず、実行ごとにログインして 1 操作だけ行って終了します。
