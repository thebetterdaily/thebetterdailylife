/**
 * Cloudflare Pages Function: POST /join
 * ------------------------------------------------------------
 * Newsletter signup for the home page and episode pages. Takes an email address and
 * subscribes it to the Beehiiv newsletter.
 *
 * Uses the same secrets as /subscribe, set in the Cloudflare dashboard:
 *   BEEHIIV_API_KEY         SECRET, from Beehiiv > Settings > API
 *   BEEHIIV_PUBLICATION_ID  starts with "pub_"
 * ------------------------------------------------------------
 */

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export async function onRequestPost(context) {
  const { request, env } = context;

  // only accept posts that come from this site's own pages
  const origin = request.headers.get("Origin");
  if (origin) {
    let sameSite = false;
    try {
      sameSite = new URL(origin).host === new URL(request.url).host;
    } catch {
      sameSite = false;
    }
    if (!sameSite) return json({ ok: false, error: "forbidden" }, 403);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: "bad_request" }, 400);
  }

  // hidden field real visitors never fill in; bots do. Pretend it worked.
  if (body && body.company) return json({ ok: true, subscribed: false });

  const email = String((body && body.email) || "").trim().toLowerCase();
  if (email.length > 254 || !EMAIL.test(email)) {
    return json({ ok: false, error: "invalid_email" }, 400);
  }

  if (!env.BEEHIIV_API_KEY || !env.BEEHIIV_PUBLICATION_ID) {
    return json({ ok: false, error: "not_configured" }, 503);
  }

  try {
    const bee = await fetch(
      `https://api.beehiiv.com/v2/publications/${env.BEEHIIV_PUBLICATION_ID}/subscriptions`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${env.BEEHIIV_API_KEY}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email,
          reactivate_existing: true,
          send_welcome_email: true,
          utm_source: "thebetterdailylife",
          utm_medium: body.from === "episode" ? "episode-page" : "home-page",
          referring_site: "thebetterdailylife.com",
        }),
      }
    );
    if (!bee.ok) return json({ ok: false, error: "beehiiv_error" }, 502);
    return json({ ok: true, subscribed: true });
  } catch {
    return json({ ok: false, error: "beehiiv_request_failed" }, 502);
  }
}

export async function onRequest(context) {
  if (context.request.method !== "POST") {
    return json({ ok: false, error: "method_not_allowed" }, 405);
  }
  return onRequestPost(context);
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
