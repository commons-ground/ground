# コモンズの AI（Discord・LINE・GitHub に同じ AI を置く）

コモンズの AI は、**入口がいくつあっても、中身は1つ**です。Discord で `/ai` と打っても、LINE で話しかけても、GitHub のコメント欄で `@claude` と書いても、同じふるまいと同じ「覚えていること」を読んだ Claude が答えます。やりとりで覚えたことは同じ置き場に戻るので、どちらの入口で育てても、両方の AI が賢くなります。

```mermaid
flowchart LR
  D["Discord<br>/ai 〇〇"] --> RD["discord-ai-member<br>（Discord に返事）"]
  G["GitHub のコメント欄<br>@claude 〇〇"] --> RG["github-ai-member<br>（コメント・プルリクエスト）"]
  M["コモンズのAIの中身<br>member.md ふるまい<br>memory.md 覚えていること<br>スキル（ground＋各コモンズ）"]
  M --> RD
  M --> RG
  RD -- "〔覚えておく〕" --> H["core:harvest で拾う"]
  RG -- "〔覚えておく〕<br>または直接プルリクエスト" --> H
  H --> M
```

## 中身の置き場

| もの | 中身 | 場所 |
| --- | --- | --- |
| ふるまい | 性格、答え方、守ること | 各コモンズのリポジトリの `discord/member.md` |
| 覚えていること | やりとりで直されたこと、決まったこと | 同じフォルダの `memory.md` |
| 呼び名・モデル・上限額 | Discord の返事の設定 | 同じフォルダの `config.json` |
| スキル | ground と各コモンズのプラグイン | `plugins/` |
| 入口ごとの決まり | Discord：`discord-ai-member/run.py` の中、GitHub：`github.md` | ここ（ground の `tools/`） |

フォルダ名が `discord/` なのは、Discord の入口を先に作ったためです（中身は両方の入口で共通）。

## 育ち方

1. やりとりの中で、人に直されたことや決まったことが出ると、AI は返事の最後に `〔覚えておく〕（1行）` と書く
2. GitHub で、記憶の置き場のリポジトリで呼ばれたときは、AI がその行を `memory.md` に足すプルリクエストも出す（自動マージで入る）
3. それ以外（Discord、別のリポジトリ）の行は、各自の Claude が core:harvest で拾い、`memory.md` に足すプルリクエストにする
4. 次に呼ばれたとき、どちらの入口の AI も新しい `memory.md` を読んで答える

`memory.md` は長くなりすぎないよう、harvest のときに重なりを1行にまとめ、古くなった行は消す。スキルにすべき手順になったものは、スキルに移して `memory.md` から消す。

## GitHub の入口を足す（各コモンズのリポジトリ）

1. 組織に [Claude の GitHub アプリ](https://github.com/apps/claude) が入っていること（コメントは `claude[bot]` の名前で出る）
2. `ANTHROPIC_API_KEY` を、組織の Actions secret（全リポジトリで使える）か、そのリポジトリの secret に入れる。API の費用はキーの持ち主に請求される
3. `.github/workflows/github-ai.yml` を置く（ground の同名ファイルが見本）。`member_repo` と `member_dir` に、そのコモンズの AI の中身の場所を書く

答えるのは、そのリポジトリに書き込める人が `@claude` と書いたときだけです（公開リポジトリで知らない人に費用を使われないため）。

## 入口を足す（Google Chat など）

中身はコモンズごとのリポジトリにあるので、新しいアプリに置くときに足すのは入口だけです。LINE（`tools/discord-agents/line.js`）が見本です。

1. 中継（`tools/discord-agents/router.js`）に受け口を足す。そのアプリの署名を確かめ、すぐ「受け取った」を返す（どのアプリも、数秒〜30秒で返さないと失敗とみなす）
2. グループでは、AI がメンションされた発言だけを拾う。知らない人に費用を使われないよう、合言葉などで答える相手を絞る
3. 答える AI のリポジトリに `repository_dispatch` を送る。`client_payload` は共通の形にする：`platform`（アプリの名前）・`question`・`user_name` と、返し先（LINE なら `to`）
4. `tools/discord-ai-member/run.py` の `post_answer` に、そのアプリへの返し方を足す。Markdown が出ないアプリなら、`build_system_prompt` にそのアプリの決まりを足す

| アプリ | 返し方 | 気をつけること |
| --- | --- | --- |
| Discord | 「考え中…」を書き換える | ― |
| LINE | プッシュメッセージ | 無料は月200通。1分以内の応答メッセージは AI に間に合わない |
| Google Chat（まだ） | Chat API で送る（アプリの権限 `chat.bot`、管理者の承認は要らない） | Google Workspace の Business・Enterprise のアカウントが要る。30秒以内に一度返す。スペースではメンションとコマンドだけが届く |

別の団体（たとえば地域の協会）に置くときは、その団体のコモンズのリポジトリ（ふるまい・覚えていること・スキル）を作り、入口の宛先をそこに向けます。

## まだ無いもの

- Discord の AI が自分で `memory.md` に書き足す道（いまは harvest 経由）
- 知識コモンズ（Notion）を両方の AI から読む道具（入口の MCP サーバーが Discord ログイン専用のため、機械用の鍵が要る）
