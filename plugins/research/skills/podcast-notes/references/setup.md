# 初めて使うときの準備

podcast-notes を動かすには、各自の手元に2つ要る。どちらも一度だけ。

| 要るもの | 何のため | 誰がやるか |
| --- | --- | --- |
| DB `podcast_episodes` | 回と解説を貯める | Claude（設計図から作る） |
| 非公開リポジトリ（GitHub） | 音声を取ってきて文字起こしする場所。書き起こしもここに置く | リポジトリを作るのは本人、中身はClaude |

## 1. DB を作る

1. 🧭 AI設定ページの接続表に `podcast_episodes` があれば、作らずにそれを使う
2. 無ければ、`schemas/research/podcast_episodes.md` の設計図どおりにNotionにDBを作り、接続表に「`podcast_episodes` ＝ 作ったDB」と書き足す

## 2. 文字起こしの場所を作る

1. 本人に、GitHubで**非公開**のリポジトリを1つ作ってもらう（名前の例：`podcast-notes`）。Claudeの権限ではリポジトリを新しく作れないことがあるため。ブラウザを操作できるなら、Claudeが github.com/new で作ってよい
2. Claudeがそのリポジトリに `references/caller.yml` を `.github/workflows/transcribe.yml` として置く
3. 🧭 AI設定ページの設定値に「`podcast_repo` ＝ そのリポジトリ（オーナー名/リポジトリ名）」と書き足す

文字起こしは GitHub Actions で動く。非公開リポジトリは Actions の無料枠（月の分数）を使う。50分の回で約50分ぶん使う（6分ずつ並列で処理するため、待ち時間は7分ほど）。無料枠の分数は GitHub の公式の料金ページで確かめる。

## 3.（任意）Notion に行を足したら、自動で文字起こしする

Claude を開かなくても、`podcast_episodes` に回の URL を入れるだけで文字起こしが始まり、終わると行に「文字起こし済」・タイトル・文字起こしのURLが入る。スマホでは、Notion アプリの共有メニューからこのDBに足せばよい。解説（手順4）は、あとで Claude に「文字起こし済の回を解説して」と頼む。

```mermaid
flowchart LR
  N["podcast_episodes<br>URL を入れる"] -- "オートメーション<br>Webhookを送信" --> R["コモンズの中継<br>/notion/…"]
  R -- "repository_dispatch" --> G["各自の非公開リポジトリ<br>transcribe.yml"]
  G -- "NOTION_TOKEN で書き戻す" --> N
```

Notion の「Webhookを送信する」は本文の形を選べず、GitHub は直接は受けないので、コモンズの中継（`tools/discord-agents` の Worker）が包み直す。中継は鍵を持たない。合言葉は Notion から届き、照らし合わせは各自のリポジトリでする。

| やること | 誰が |
| --- | --- |
| 1. GitHub アプリ「Commons Agents」を、文字起こしのリポジトリに入れる（「Only select repositories」でそのリポジトリだけ）。分身の AI と同じアプリ | 本人 |
| 2. Notion で接続（内部インテグレーション）を作り、権限を「コンテンツを読む・更新する」にして、`podcast_episodes` をその接続に共有する。スキルDBの同期（notion-skill-sync）と同じ接続でよい | 本人 |
| 3. 合言葉を決める（16文字以上のでたらめな文字列。パスワード管理アプリで作るとよい） | 本人 |
| 4. リポジトリの Settings → Secrets に `NOTION_TOKEN`（2の鍵）と `HOOK_SECRET`（3の合言葉）を入れる | 本人 |
| 5. リポジトリの `transcribe.yml` を最新の `caller.yml` にする | Claude |
| 6. `podcast_episodes` にオートメーションを作る（下） | 本人（合言葉を入れるため） |

オートメーションの中身

- きっかけ：「URL」が編集されたとき（行を足しただけでは動かない。URL が空なら中継は何もしない）
- アクション：「Webhookを送信する」
  - URL：`<中継の URL>/notion/<オーナー名>/<リポジトリ名>/podcast-transcribe`（中継の URL は世話役に聞く）
  - カスタムヘッダー：キー `X-Hook-Secret`、値は3の合言葉
  - 送るプロパティ：`URL`

「Webhookを送信する」は Notion の有料プランで使える。失敗すると、Notion がオートメーションを止めて設定の横に「！」を出す（再開は手で）。止まるのは、合言葉が無いときと、リポジトリにアプリが入っていないときだけ。文字起こしそのものの失敗は、行が「エラー」になり、メモに理由と実行のURLが入る。

文字起こしは私的な学習用。リポジトリは非公開のままにする。
