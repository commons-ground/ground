# 試行一覧

トライアル期間のあいだ、話し合いや使い方から出たアイデアは、まず入れてみて、おかしければ取り下げる。ここはその一覧。足し方と見直し方は core の harvest と sieve スキルにある。載せるのは影響が中以上のもの（[篩](sieve.md)）。

- **状態**：試行中 → 定着 か 取り下げ
- **見直し**：入れてから1か月が目安。分からなければ1か月延ばし、2回延ばしたら取り下げる
- **効いたと言える印**：入れるときに、どの記録で、いつまでに、どうなっていれば定着とするかを1行で書く（propose-change の4）。見直しでは、👍・👎 の声より先に、この記録を見る。記録に残らないものは「記録に残らない」と書く。それ自体が見直しの材料になる。健康診断は、印が空の「試行中」の行を知らせる
- **出どころ**：人の名前は書かず、「参加者」「世話役」などの役割で書く（公開のリポジトリなので）
- 11月に入れた試行は、年末に見直しが重ならないよう、1月中旬の「棚卸しの会」（Discord の通話）でまとめて見直す。会で出た〔提案〕は、人が見てから篩に回す

| 入れた日 | 何を | 出どころ | 場所 | 見直し | 状態 | 効いたと言える印（2027-01-15 までに） |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-24 | 会議・Discord・会話から改善を拾って入れる（core の harvest） | 参加者の打ち合わせ | ground `plugins/core/skills/harvest` | 2027-01-15 | 試行中 | 本文に「harvest」とある、拾った改善のプルリクエストが2本以上マージされている |
| 2026-11-24 | 各自の Claude から Discord を読み書きし、作ったものを知らせる（place の commons-chat、コネクタから届く） | 参加者の打ち合わせ | ground `plugins/place/skills/commons-chat` | 2027-01-15 | 試行中 | 各自の Claude から Discord に書いた投稿（「（Claude 経由）」の付いたもの）が5件以上ある |
| 2026-11-24 | スキルに加えて、知識とアプリも共有する（propose-change の7、`docs/apps/`） | 参加者の打ち合わせ | ground `plugins/core/skills/propose-change` | 2027-01-15 | 試行中 | `docs/apps/` にアプリが1つ以上ある、または知識コモンズへ書き戻す提案が1件以上ある |
| 2026-11-24 | GitHub につないでいない人の提案を Discord の「〔提案〕」で受ける | 参加者の打ち合わせ | ground `plugins/core/skills/propose-change`・`commons-chat` | 2027-01-15 | 試行中 | Discord の `#提案` から作られた篩のカードが3枚以上ある |
| 2026-11-24 | はじめかたに「Discord に入り、入口を Discord でログインしてつなぐ」を足す | 参加者の打ち合わせ | ground `docs/getting-started.md`・`docs/index.html` | 2027-01-15 | 試行中 | はじめかたを見て新しく承認（✅）されたメンバーが1人以上いて、はじめかたへの「分からない」の声が `#提案` に無い |
| 2026-11-24 | 知識コモンズの入口に「Discord でログイン」（参加者コードを配らなくてよい） | 参加者の打ち合わせ | winegrowers `servers/commons-mcp` | 2027-01-15 | 試行中 | 参加者コードを配らずに入口につないだメンバーの、知識コモンズへの書き込み（名前の付いたもの）が1件以上ある |
| 2026-11-25 | GitHub の `@claude` に、Discord の AI と同じふるまい・覚えていることで答える。やりとりの「〔覚えておく〕」を harvest で `memory.md` に戻す | 世話役 | ground `tools/ai-member`・`.github/workflows/github-ai*.yml` | 2027-01-15 | 試行中 | GitHub の `@claude` の実行（github-ai）が3回以上あり、〔覚えておく〕が `memory.md` に1行以上入っている |
| 2026-11-25 | Discord の通話を `/record` で録り、文字起こし・議事録・〔提案〕まで自動で出す | 世話役の依頼 | ground `tools/discord-meeting` | 2027-01-15 | 試行中 | `/record` で作った議事録が3回以上ある（discord-meeting の実行） |
| 2026-11-25 | Discord での AI とのやり取りをコマンドにそろえる（/ai・/propose・/record・/help・「コモンズに提案」） | 世話役の依頼 | ground `tools/discord-ai-member` | 2027-01-15 | 試行中 | 使われた記録の Issue で、`/ai`・`/propose` の行が月10行以上ある |
| 2026-11-25 | 提案の置き場を Discord の `#提案` に1本化（書けば提案、/propose・「コモンズに提案」も `#提案` に載る） | 世話役（Discord） | ground `tools/discord-ai-member` | 2027-01-15 | 試行中 | `#提案` から作られた篩のカードが、GitHub の Issue から直接出た〔提案〕より多い |
| 2026-11-25 | 篩（ふるい）：提案を篩のカード（Issue）にまとめ、一般化し、影響の小・中・大で振り分けてから入れる。小は試行一覧にも Discord にも出さない | 世話役の依頼 | ground `plugins/core/skills/sieve`・`tools/sieve`・`docs/sieve.md` | 2027-01-15 | 試行中 | 〔提案〕の8割以上が、出てから24時間以内に篩のカードになっている（健康診断が知らせた件数で数える） |
| 2026-11-25 | 篩に3つ足す：`#提案` に直接書いた発言を中継の見回りで拾う、書き込みの前の機械の点検（門 `safe.py`）、見直しで 👍・👎 を7日聞く | 世話役 | ground `tools/sieve`・`tools/discord-agents/router.js`・`plugins/core/skills/sieve` | 2027-01-15 | 試行中 | `#提案` に直接書いた発言から作られたカードが1枚以上あり、見直しの声かけ（👍・👎）が1回以上走っている |
| 2026-11-24 | 自動で動く仕組みは「出来事 → すでにある見回りへの相乗り → 新しい定期実行」の順で起こし方を選ぶ（making-skills の7） | 世話役 | ground `plugins/core/skills/making-skills` | 2027-01-15 | 試行中 | 11/24 以降に足した自動の仕組みで、新しい定期実行（cron）を足したものが0 |
| 2026-11-25 | Discord で `@コモンズのAI` とメンションしても、`/ai` と同じ AI が返信で答える（中継の毎分の見回りに相乗り。篩のカード winegrowers#16） | 参加者（Discord） | ground `tools/discord-agents/router.js`・`tools/discord-ai-member/run.py` | 2027-01-15 | 試行中 | 使われた記録の Issue で、呼ばれ方「メンション」の行が月5行以上ある |
| 2026-11-26 | Claude Code の装置を ground に返し・取り込む仕組み（apparatus の growth-loop）と、最初の取り込み（core の grounding・premise-doubt・step-fidelity・expert-questions と writing-for-humans への追記、apparatus の adr-authoring と hook 2本）。返すときは人が「はい」と言ってから出し、hook は門番が人に回す。最初のリポジトリは当面「返すだけ」（取り込まない） | 世話役の依頼 | ground `plugins/apparatus`・`plugins/core`・`docs/apparatus.md` | 2027-01-15 | 試行中 | growth-loop で ground に返したプルリクエスト、または ground から取り込んだ記録が1件以上ある |
| 2026-11-29 | 場の作法（commons-chat・knowledge-qa）を、マーケットプレイスでなくコモンズの入口（コネクタ）から道具と一緒に配る（Skills over MCP、プラグイン `place`） | 世話役 | ground `plugins/place`・`docs/plugins-and-schemas.md` の5、winegrowers `plugins/place`・`servers/commons-mcp/skills.json` | 2027-01-15 | 試行中 | 使われた記録の Issue のスキルの列に、commons-chat か knowledge-qa が1回以上出る |
| 2026-11-30 | ポッドキャストの文字起こしを、Notion に URL を入れたら自動で起こし、終わったら行に書き戻す（Notion のオートメーション → 中継の `/notion/…` → 各自のリポジトリ。Claude の定期実行を使わない） | 参加者 | ground `tools/discord-agents/router.js`・`.github/workflows/podcast-transcribe.yml`・`tools/podcast/notion_update.py`・`plugins/research/skills/podcast-notes` | 2027-01-15 | 試行中 | Notion に URL を入れて自動で起きた文字起こし（podcast-transcribe）が3回以上成功している |
| 2026-12-06 | 篩の判定の試験集：一般化した実例を `tools/sieve/eval/cases.jsonl` に置き、判定の文を変えるプルリクエストでは前後の全件の結果を本文に付ける（最初は手で流す。篩のカード #149） | 外の知見（見張り） | ground `tools/sieve/eval` | 2027-01-06 | 試行中 | 判定の文を変えたプルリクエストが、前後の全件の結果を本文に付けている（1本以上。無ければ「変える機会が無かった」と書く） |
| 2026-12-03 | 見張り：外の知見（技術ブログ・研究・公式の更新）を、自分たちの困りごとに当てて直しにし、篩に通して入れる。2週に1回の定期の見回りと、Issue のラベル `外の知見` の受け箱。止まったら健康診断が知らせる | 世話役の依頼 | ground `plugins/core/skills/scout`・`docs/scout.md`・`docs/scout/ledger.md`・`tools/discord-agents/router.js` | 2027-01-15 | 試行中 | 見張りの台帳の「入れた候補」の結果に「効いた」が1件以上ある |
| 2026-12-06 | 試行に「効いたと言える印」を入れるときに書く（この列）。見直しでは声より先に印の記録を見る。健康診断が、印の空の行を知らせる | 外の知見（世話役が持ち込んだ記事） | ground `docs/trials.md`・`plugins/core/skills/propose-change`・`sieve`・`harvest`・`tools/discord-agents/router.js` | 2027-01-15 | 試行中 | 1/15 の棚卸しで、試行18件のうち12件以上を、👍・👎 の数でなく印の記録で定着か取り下げに決められる |
| 2026-12-06 | 自動の仕事は「成功」でなく「成果が出たか」で見る。1日たっても篩のカードにならない〔提案〕を健康診断が知らせ、篩のジョブは safe.py がはじかれたら失敗にする | 外の知見（世話役が持ち込んだ記事） | ground `tools/discord-agents/router.js`・`.github/workflows/sieve.yml`・`plugins/core/skills/when-to-ask` | 2027-01-15 | 試行中 | 1/15 までのあいだ、〔提案〕が1日以上カードにならないまま、健康診断にも出ずに残った件数が0 |
| 2026-12-06 | 書き方の決まりのうち数えられるものを、出す前に道具で数える（writing-for-humans の `scripts/check.sh`） | 外の知見（世話役が持ち込んだ記事） | ground `plugins/core/skills/writing-for-humans` | 2027-01-15 | 試行中 | Trasage の資料づくりで人が直した箇所20件に当てて、道具が先に見つけられたものが半分以上 |
| 2026-12-06 | 新しいスキルは、効いたと言える印と見直す日を付けて入れ、見直す日に印が出ていなければ外す（making-skills） | 外の知見（世話役が持ち込んだ記事） | ground `plugins/core/skills/making-skills` | 2027-03-06 | 試行中 | 3か月で、印が出ずに外したスキルが1つ以上あり、外したあとに「戻して」の声が出ない |
| 2026-12-06 | 週に1回（月曜の朝）、先週マージされたプルリクエストの題を `#お知らせ` にまとめて出す。Claude は使わず、毎分の見回りに相乗り。入ったものが無い週は出さない（篩のカード #153） | 外の知見（見張り）、世話役の依頼 | ground `tools/discord-agents/router.js` | 2027-01-15 | 試行中 | 1/15 までに、月曜の週のまとめが4回以上 `#お知らせ` に出ている。世話役が「週の全体が分かる」と答える、または 👎 が付かない |
| 2026-12-06 | コモンズのAIの発言への返信（Discord の返信機能）は、メンションなしでも呼びかけとして答える。決まった規則だけで判定し、判定の AI は使わない（篩のカード #151） | 外の知見（見張り）、世話役の依頼 | ground `tools/discord-agents/router.js` | 2027-01-06 | 試行中 | AI の発言への返信に出た答えのうち、👎 が付いたもの（人どうしの会話への割り込み）が2割未満。返事の 👎 の数で数える |
| 2026-12-06 | Discord のスレッドの中で呼ばれたら、チャンネルの直近でなく、スレッドの元の発言とスレッドの発言（上限100件）を読んで答える。チャンネルは今までどおり。上限額は変えない（篩のカード #155） | 外の知見（見張り）、世話役の依頼 | ground `tools/discord-ai-member/run.py` | 2027-01-06 | 試行中 | スレッド内の呼び出しで、同じ前提を聞き直す返信が出ない。費用が上限額に当たって失敗した件数が0（実行の記録で数える） |
| 2026-12-06 | 健康診断に「実行の起動失敗（startup_failure）」を足し、知らせを出した日は、コモンズのAI（読むだけ）に一次調査を頼んで知らせへの返信で答えさせる | 外の知見（世話役が持ち込んだ記事）、篩のカード #152 | ground `tools/discord-agents/router.js` | 2027-01-15 | 試行中 | 1/15 までに出た知らせのうち、返信の「人にしてほしいこと」だけで人が原因に着けた（エラー画面を見に行かなかった）ものが半分以上。知らせへの返信の有無と、世話役の「役に立った／立たない」の声で数える |
| 2026-12-12 | 仕組み・道具・支え方を作る・直すときは、言われなくても順応的管理で進める（core の adaptive-management、基本ルールの8）。健康診断が見直し日を過ぎた試行を知らせた日は、コモンズのAIが印の記録から判定案を返す | 世話役の依頼 | ground `plugins/core/skills/adaptive-management`・`basic-rules`・`tools/discord-agents/router.js` | 2027-01-15 | 試行中 | 1/15 までに、仕組みづくりの最初の報告の8割以上に、あり方・物差し・やめる日が書かれている。世話役が「順応的管理で」と言い直した回数が1回以下。Claude が自分から出した定着・取り下げのプルリクエストが1本以上ある |
| 2026-12-15 | 長い提案をコネクタで分けて投稿したとき、どの断片にも「（Claude 経由・i/n）」の署名を付け、中継は最後の断片で前の断片を集めて1件で篩に渡す（winegrowers のコネクタと ground の中継の両方） | 外の知見（見張り） | ground `tools/discord-agents/router.js`、winegrowers `servers/commons-mcp/src/discord.ts` | 2027-01-15 | 試行中 | 1/15 までのあいだ、篩の結果に「断片で読めない」の保留が0で、分けて投稿された提案が1件のカードになっている（篩の実行の結果で数える） |
| 2026-12-15 | writing-for-humans に「判断の資料」の型（案を比べて決めてもらう資料。調べた記録と分ける）を足し、根拠はトグルか末尾の出典に置く決まりと、check.sh の字数・出典の印の数えを足す | 利用者の指摘（篩のカード winegrowers #45） | ground `plugins/core/skills/writing-for-humans`（SKILL.md、references/page-types.md、scripts/check.sh） | 2027-01-15 | 試行中 | 判断の資料を作った会話で、人から「長い」「読みづらい」と直された回数。1か月で同じ種類の指摘が出ていなければ残す（記録は各自の会話。篩のカードへの報告で数える） |
| 2026-12-15 | 新しいスキル core:source-rigor を足す。法令・要領・規程・契約など原典が多い分野で、答えと案を「ゴールと完了の条件」（主張の台帳・決まりの8層の地図・例外の参照・当てはめ・前例・外からの照合・版）で縛る | 外の知見（見張り）、篩のカード winegrowers #46 | ground `plugins/core/skills/source-rigor` | 2027-01-15 | 試行中 | 1/15 までに、助成金・税・労務・契約の判断で、返答末尾に「原典確認：…」の1行が付いた件数。人から「どこに書いてある？」「うちにも当てはまる？」と聞き返された回数が、使わなかった判断より減っている（記録は各自の会話。篩のカードへの報告で数える） |
| 2026-12-23 | アプリの共有は「機能はみんなで、データはそれぞれで」にする。外への通信を止める1行（CSP）を全アプリに入れ、validate で点検する | 世話役 | ground `docs/app-sharing.md`・`tools/apps/check.py` | 2027-01-23 | 試行中 | 1/23 までに、点検を通ったアプリが2つ以上あり、記録が外へ出た・消えたという声が #相談 に0件 |
| 2027-01-01 | 健康診断に「この1日に途中で落ちた自動の仕事」を足す（プルリクエストの検査は除く）。篩が続けて落ち、`#提案` の提案が9日間止まっていたのに、だれも気づけなかったため | 外の知見（見張り） | ground `tools/discord-agents/router.js` | 2027-02-01 | 試行中 | 2/1 までに落ちた篩・コモンズのAI・議事録の実行が、すべて翌朝の健康診断に出ている（Actions の記録と `#お知らせ` を照らして数える）。直しようのない知らせが週に3件を超えない |

## できなかったこと

AI や仕組みで試して、できなかったこと。道具やモデルが変わったら試し直す（[順応的管理](adaptive-management.md)の守る決まり4）。人の名前・事業データは書かない。

| 日付 | 何をしようとしたか | 何を試し、何で確かめたか | 次に試す条件 |
| --- | --- | --- | --- |
