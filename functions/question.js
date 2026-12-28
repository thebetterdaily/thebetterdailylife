/**
 * Cloudflare Pages Function: POST /question
 * ------------------------------------------------------------
 * The "Send to Prashant" form on the Ask page. Emails the question.
 * Nothing about the question is stored here.
 *
 * Settings (Cloudflare dashboard, same ones functions/auth.js uses):
 *   RESEND_API_KEY  SECRET, from resend.com
 *   RESEND_FROM     sender on the verified domain
 *   ASK_TO          optional, where questions go (default hello@)
 *   PORTFOLIOS      KV, used only for short-lived counters that stop spam
 * ------------------------------------------------------------
 */

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PER_VISITOR_HOUR = 5;
const PER_DAY = 60;

export async function onRequestPost({ request, env }) {
  // only accept posts that come from this site's own pages
  const origin = request.headers.get("Origin");
  let sameSite = false;
  try {
    sameSite = new URL(origin).host === new URL(request.url).host;
  } catch {
    sameSite = false;
  }
  if (!sameSite) return json({ ok: false, error: "forbidden" }, 403);

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: "bad_request" }, 400);
  }
  if (!body || typeof body !== "object") return json({ ok: false, error: "bad_request" }, 400);

  // hidden field real visitors never fill in; bots do. Pretend it worked.
  if (body.company) return json({ ok: true });

  const question = String(body.question || "").trim().slice(0, 1500);
  const name = line(body.name, 60);
  const email = line(body.email, 200);
  if (!question) return json({ ok: false, error: "empty" }, 400);
  if (email && !EMAIL.test(email)) return json({ ok: false, error: "invalid_email" }, 400);
  if (!env.RESEND_API_KEY) return json({ ok: false, error: "not_configured" }, 503);

  if (env.PORTFOLIOS && !(await allowed(env.PORTFOLIOS, request))) {
    return json({ ok: false, error: "too_many" }, 429);
  }

  const text = [
    question,
    "",
    "----",
    "Name: " + (name || "not given"),
    "Email: " + (email || "not given"),
    "May be used without their name: " + (body.share === true ? "YES" : "NO, please ask first"),
    "Sent from thebetterdailylife.com/ask",
  ].join("\n");

  const mail = {
    from: env.RESEND_FROM || "The Better Daily Life <noreply@thebetterdailylife.com>",
    to: [env.ASK_TO || "hello@thebetterdailylife.com"],
    subject: "Ask page: " + line(question, 70),
    text,
  };
  if (email) mail.reply_to = email;

  try {
    const sent = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: "Bearer " + env.RESEND_API_KEY, "Content-Type": "application/json" },
      body: JSON.stringify(mail),
    });
    if (!sent.ok) {
      console.log("question email failed", sent.status);
      return json({ ok: false, error: "email_error" }, 502);
    }
    return json({ ok: true });
  } catch {
    return json({ ok: false, error: "email_error" }, 502);
  }
}

export async function onRequest(context) {
  if (context.request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405);
  return onRequestPost(context);
}

// one line, no control characters
function line(v, max) {
  return String(v || "").replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, max);
}

// counters only: a scrambled visitor id for an hour, and a daily total
async function allowed(kv, request) {
  try {
    const day = new Date().toISOString().slice(0, 10);
    const ip = request.headers.get("CF-Connecting-IP") || "unknown";
    const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(day + ip));
    const id = [...new Uint8Array(hash)].slice(0, 12).map((b) => b.toString(16).padStart(2, "0")).join("");
    const mine = "askrate:" + id, total = "askday:" + day;
    const a = +(await kv.get(mine)) || 0, b = +(await kv.get(total)) || 0;
    if (a >= PER_VISITOR_HOUR || b >= PER_DAY) return false;
    await kv.put(mine, String(a + 1), { expirationTtl: 3600 });
    await kv.put(total, String(b + 1), { expirationTtl: 172800 });
    return true;
  } catch {
    return true;
  }
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json" } });
}
