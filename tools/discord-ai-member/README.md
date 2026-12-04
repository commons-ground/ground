# discord-ai-member

コモンズの Discord に AI を置く仕組みです。GitHub の `@claude` と同じ AI です（`tools/ai-member/README.md`）。Discord で `/ai 〇〇` と打つと、そのコモンズのスキル（土台の ground と、そのコモンズのプラグイン）を読んだ Claude が、同じチャンネルに答えます。

## コマンド

AI とのやり取りは、すべて Discord のコマンドの形にそろえます。名前は短い英語にし、説明は日本語にします。`/` を打つと候補と説明が出るので、覚えなくても使えます。

| コマンド | すること | どこで動くか |
|:--|:--|:--|
| `/ai 質問` | AI に聞く | GitHub Actions の Claude |
| `@コモンズのAI 質問` | AI に聞く（元の発言への返信で答える。1〜2分かかる） | 中継（`tools/discord-agents`）→ GitHub Actions の Claude |
| LINE で話しかける（グループでは @メンション） | AI に聞く（1〜2分で答えが届く）。合言葉を送った人・グループだけ | 中継の `/line`（`tools/discord-agents/line.js`）→ GitHub Actions の Claude |
| `/propose 内容` | 提案を `#提案` に載せる（`#提案` に直接書いてもよい）。篩の仕組みがあとで拾う | GitHub Actions（ボットの鍵で書く） |
| 発言の「アプリ」→「コモンズに提案」 | その発言を `#提案` に載せる | GitHub Actions |
| `/record start`・`/record stop` | 通話を録って、議事録と提案まで作る（`tools/discord-meeting`） | GitHub Actions |
| `/help` | コマンドの一覧（本人にだけ見える） | 受け口だけ |

コマンドを足すとき：

1. `commands.json` に足す（名前は短い英語、説明は日本語）
2. 中継の `tools/discord-agents/interactions.js` に振り分けを足す。3秒で済むものは受け口でその場に返し、時間がかかるものは repository_dispatch で GitHub Actions に渡す。`HELP` も合わせる
3. 受け口を置き直し、`discord-commands` の workflow で登録し直す

## 流れ

```
Discord で /ai 〇〇
  → 受け口（中継の Worker の `/interactions`、tools/discord-agents/interactions.js）
      署名を確かめ、すぐ「考え中…」を返し、repository_dispatch で渡す
  → 各コモンズのリポジトリの workflow
  → この ground の workflow（.github/workflows/discord-ai-member.yml）
      run.py が、呼び出し側と ground のプラグインを読み込んだ Claude で答えを作り、
      「考え中…」を答えに書き換える
```

- 返事は Discord から渡される一時的な合鍵（15分有効）で書き戻すので、答えるだけならボットの鍵は要りません
- ボットの鍵があれば、チャンネルの直近のやりとりも読んで、話の流れを踏まえて答えます
- 公開リポジトリでも動かせるよう、質問・答え・チャンネルの中身はログに出しません。実行ページには費用と使ったスキルだけを残します

## 置き場所

| もの | 場所 |
|:--|:--|
| 受け口 | 中継（`tools/discord-agents`）の `/interactions`。Discord 開発者画面の Interactions Endpoint URL に中継の URL ＋ `/interactions` を入れる |
| 返事を作る処理 | `run.py`（ground の workflow から動く） |
| コマンドの登録 | `register.py`（最初に1回） |
| 呼び名・モデル・上限額 | 呼び出し側の `discord/config.json` |
| ふるまい（性格・決まり） | 呼び出し側の `discord/member.md` |
| 覚えていること | 呼び出し側の `discord/memory.md`（GitHub の AI と共通。`tools/ai-member/README.md`） |

## 鍵（リポジトリには置かない）

| 名前 | 置き場 |
|:--|:--|
| `ANTHROPIC_API_KEY` | 呼び出し側のリポジトリの Actions secrets（キーの持ち主に請求される） |
| `DISCORD_BOT_TOKEN` | 呼び出し側のリポジトリの Actions secrets（コマンドの登録と、チャンネルを読むのに使う） |
| `GITHUB_TOKEN`（dispatch 用） | Cloudflare Worker の Secret |
| `LINE_CHANNEL_ACCESS_TOKEN` | 呼び出し側の Actions secrets と、Cloudflare Worker の Secret（LINE の入口を使うときだけ） |
| `LINE_CHANNEL_SECRET`・`LINE_PASSPHRASE` | Cloudflare Worker の Secret（LINE の入口を使うときだけ） |
| `DISCORD_PUBLIC_KEY`・`REPO` | Cloudflare Worker の変数（秘密ではない） |

## 呼び出し側の workflow

```yaml
on:
  repository_dispatch:
    types: [discord-interaction, discord-mention, line-message]
permissions:
  contents: write  # 〔覚えておく〕を篩に渡す（repository_dispatch）小さな仕事だけが使う。返事の仕事は読むだけ
  issues: write    # 〔覚えておく〕を Issue「覚えておく候補」にためる
jobs:
  reply:
    uses: commons-ground/ground/.github/workflows/discord-ai-member.yml@main
    with:
      payload: ${{ toJSON(github.event.client_payload) }}
    secrets:
      ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      DISCORD_BOT_TOKEN: ${{ secrets.DISCORD_BOT_TOKEN }}
      LINE_CHANNEL_ACCESS_TOKEN: ${{ secrets.LINE_CHANNEL_ACCESS_TOKEN }}  # LINE の入口を使うときだけ
```

## まだ無いもの

- Google Chat などほかのアプリの入口（足し方は `tools/ai-member/README.md` の「入口を足す」）

- 知識コモンズ（Notion）を読む道具。いまは Web 検索とスキルだけで答える
- 📌 を付けた発言を集めて、知識コモンズや GitHub の提案に移す仕組み

## LINE の入口

LINE で話しかけても、Discord の `/ai` と同じ AI（同じふるまい・覚えていること・スキル）が答えます。受け口は中継の `/line`（`tools/discord-agents/line.js`）で、答えは `run.py` が LINE のプッシュメッセージで返します。

LINE ならではの決まりが3つあります。

- **答えはプッシュで返す。** 無料の応答メッセージは、受けてから1分以内しか使えません。AI は1〜2分かかるので、答えは通数に数えるプッシュになります。無料のコミュニケーションプランは月200通（追加なし）なので、中継が1か月に答える回数を `LINE_MONTHLY_MAX`（既定180）で止めます。足りなくなったら有料のプランにするか、上限を見直す
- **グループでは @メンションだけに答える。** 人どうしの会話に割り込まないため。1対1では、待っているあいだローディング表示を出す（通数に数えない）
- **合言葉を送った人・グループにだけ答える。** 友だち追加は誰でもできるので、知らない人に API の費用を使われないようにする

置き方（世話役）：

1. LINE Developers で Messaging API のチャネルを作る（グループで使うなら「グループトーク・複数人トークへの参加を許可する」をオン）。Webhook URL に中継の URL ＋ `/line` を入れ、「Webhookの利用」をオンにする
2. 中継の Worker に、変数 `LINE`（`{"repo": "答える AI のリポジトリ"}`）と、Secret `LINE_CHANNEL_SECRET`・`LINE_CHANNEL_ACCESS_TOKEN`・`LINE_PASSPHRASE` を入れ、deploy-workers で置き直す
3. 答える AI のリポジトリの Actions secrets に `LINE_CHANNEL_ACCESS_TOKEN` を入れ、呼び出し側の workflow の `types` に `line-message` を足す
4. 参加者に、LINE の友だち追加の QR と合言葉を伝える
