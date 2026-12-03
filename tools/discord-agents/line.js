// LINE の受け口（中継 router.js の /line）
//
// LINE で話しかけられたら、Discord の /ai と同じコモンズのAI（tools/discord-ai-member）に
// repository_dispatch（line-message）で渡す。答えは run.py が LINE のプッシュメッセージで返す。
// 中身（ふるまい・覚えていること・スキル）は Discord と同じ。ここは入口を足すだけ。
//
// LINE ならではの事情
//   - 無料の「応答メッセージ」は、Webhook を受けてから1分以内・1回だけ。AI は1〜2分かかるので、
//     答えはプッシュで返す（通数に数える。無料のコミュニケーションプランは月200通・追加なし）
//   - そのため、1か月に答える回数を LINE_MONTHLY_MAX（既定180）までにし、超えたら応答メッセージで断る
//   - 1対1では「考え中」の代わりにローディング表示（最大60秒、通数に数えない）。グループでは使えないので、
//     応答メッセージで「考え中…」を返す（通数に数えない）
//   - グループ・複数人トークでは、ボットが @メンションされた発言だけに答える（人どうしの会話に割り込まない）
//   - 友だち追加は誰でもできるので、合言葉（LINE_PASSPHRASE）を送った人・グループにだけ答える
//
// 必要な設定（中継の Worker。リポジトリには ID や鍵を書かない）
//   変数    LINE                 JSON {"repo": "commons-ground/winegrowers"}。答える AI のリポジトリ
//   Secret  LINE_CHANNEL_SECRET  LINE のチャネルシークレット（署名を確かめる）
//   Secret  LINE_CHANNEL_ACCESS_TOKEN  チャネルアクセストークン（ローディング表示・応答メッセージ）
//   Secret  LINE_PASSPHRASE      合言葉（参加者にだけ伝える）
//   変数    LINE_MONTHLY_MAX     （任意）1か月に答える回数の上限。既定180
// LINE Developers の「Webhook URL」に、中継の URL ＋ /line を入れる。

const LINE_API = "https://api.line.me/v2/bot";
const PER_USER_PER_HOUR = 10;
const THINKING = "🤔 考え中…（1〜2分で答えが届きます）";
const STUCK = "😵 うまく動きませんでした。少しあとで、もう一度話しかけてください。";
const ASK_PASSPHRASE = "このAIは、コモンズの参加者向けです。世話役から聞いた合言葉を送ってください。";
const WELCOME = "合言葉を確かめました。これから質問に答えます（答えが届くまで1〜2分かかります）。";
const MONTH_FULL = "今月の答えられる回数を使い切りました。来月またどうぞ（急ぎは Discord の /ai で）。";

export async function handleLine(request, env, ctx, dispatch) {
  const raw = await request.text();
  if (!(await validSignature(raw, request.headers.get("x-line-signature"), env.LINE_CHANNEL_SECRET))) {
    return new Response("bad signature", { status: 401 });
  }
  const body = JSON.parse(raw || "{}");
  // LINE は非同期の処理を勧めている。すぐ 200 を返し、中身はあとで処理する
  ctx.waitUntil(
    Promise.all((body.events || []).map((ev) => handleEvent(env, ev, dispatch).catch((e) => console.log(`line: ${e.message}`)))),
  );
  return new Response("ok");
}

async function validSignature(raw, signature, secret) {
  if (!signature || !secret) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(raw)));
  const expected = btoa(String.fromCharCode(...mac));
  if (expected.length !== signature.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ signature.charCodeAt(i);
  return diff === 0;
}

async function handleEvent(env, ev, dispatch) {
  if (ev.type !== "message" || ev.message?.type !== "text") return;
  // 再送で同じイベントが2回来ることがある
  if (ev.webhookEventId) {
    const k = `line:ev:${ev.webhookEventId}`;
    if (await env.STATE.get(k)) return;
    await env.STATE.put(k, "1", { expirationTtl: 86400 });
  }
  const src = ev.source || {};
  const userId = src.userId || "";
  const isGroup = src.type === "group" || src.type === "room";
  const chatId = src.groupId || src.roomId || userId;
  if (!chatId) return;

  let text = ev.message.text || "";
  if (isGroup) {
    // グループでは、ボットへの @メンションだけに答える
    const mine = (ev.message.mention?.mentionees || []).filter((x) => x.isSelf);
    if (!mine.length) return;
    for (const x of [...mine].sort((a, b) => b.index - a.index)) text = text.slice(0, x.index) + text.slice(x.index + x.length);
  }
  text = text.trim();

  // 合言葉：その人（1対1）またはそのグループを登録する
  const allowed = (await env.STATE.get(`line:ok:${chatId}`)) || (userId && (await env.STATE.get(`line:ok:${userId}`)));
  if (!allowed) {
    if (env.LINE_PASSPHRASE && text === env.LINE_PASSPHRASE) {
      await env.STATE.put(`line:ok:${chatId}`, "1");
      return replyText(env, ev.replyToken, WELCOME);
    }
    // 1対1では合言葉を頼む。グループでは黙る（知らない人の会話を邪魔しない）
    if (!isGroup) await replyText(env, ev.replyToken, ASK_PASSPHRASE);
    return;
  }
  if (!text) return;

  // 1人1時間の回数と、1か月の回数（プッシュの通数）の上限
  const hour = new Date().toISOString().slice(0, 13);
  const uk = `line:n:${userId || chatId}:${hour}`;
  const n = Number((await env.STATE.get(uk)) || 0);
  if (n >= PER_USER_PER_HOUR) return replyText(env, ev.replyToken, "少し聞きすぎです。1時間ほどあけてから、また聞いてください。");
  const mk = `line:month:${new Date().toISOString().slice(0, 7)}`;
  const used = Number((await env.STATE.get(mk)) || 0);
  if (used >= Number(env.LINE_MONTHLY_MAX || 180)) return replyText(env, ev.replyToken, MONTH_FULL);

  const cfg = json(env.LINE);
  if (!cfg?.repo) return console.log("line: 変数 LINE に repo がない");
  if (!isGroup) await line(env, "/chat/loading/start", { chatId, loadingSeconds: 60 }).catch(() => {});

  const r = await dispatch(cfg.repo, {
    event_type: "line-message",
    client_payload: {
      platform: "line",
      command: "line",
      question: text.slice(0, 2000),
      to: chatId,
      in_group: isGroup,
      user_name: await displayName(env, src),
      guild_id: env.DISCORD_GUILD_ID || "", // 〔提案〕を Discord の #提案 に回すため
    },
  }).catch((e) => ({ ok: false, status: e.message }));
  if (!r.ok) return replyText(env, ev.replyToken, STUCK);
  await env.STATE.put(uk, String(n + 1), { expirationTtl: 7200 });
  await env.STATE.put(mk, String(used + 1), { expirationTtl: 40 * 86400 });
  if (isGroup) await replyText(env, ev.replyToken, THINKING);
}

// 呼びかけに使う名前（AI に渡すだけ。ログには出さない）
async function displayName(env, src) {
  if (!src.userId) return "";
  const path =
    src.type === "group" ? `/group/${src.groupId}/member/${src.userId}`
    : src.type === "room" ? `/room/${src.roomId}/member/${src.userId}`
    : `/profile/${src.userId}`;
  try {
    const r = await fetch(LINE_API + path, { headers: { Authorization: `Bearer ${env.LINE_CHANNEL_ACCESS_TOKEN}` } });
    return r.ok ? (await r.json()).displayName || "" : "";
  } catch {
    return "";
  }
}

// 応答メッセージ（無料。受けてから1分以内・1回だけ）
async function replyText(env, replyToken, text) {
  if (!replyToken) return;
  await line(env, "/message/reply", { replyToken, messages: [{ type: "text", text }] }).catch((e) => console.log(`line reply: ${e.message}`));
}

async function line(env, path, body) {
  const r = await fetch(LINE_API + path, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.LINE_CHANNEL_ACCESS_TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`${path} ${r.status}`);
}

function json(s) {
  try {
    return typeof s === "string" ? JSON.parse(s) : s || null;
  } catch {
    return null;
  }
}
