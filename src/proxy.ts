import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { crmPassword, crmReady, crmUser } from "@/lib/crm/config";

/** Закрытая часть сайта: /studio и её API. Всё остальное проходит без изменений. */
export const config = {
  matcher: ["/studio/:path*", "/api/studio/:path*"],
};

const enc = new TextEncoder();

async function same(a: string, b: string): Promise<boolean> {
  const [ha, hb] = await Promise.all([
    crypto.subtle.digest("SHA-256", enc.encode(a)),
    crypto.subtle.digest("SHA-256", enc.encode(b)),
  ]);
  const va = new Uint8Array(ha);
  const vb = new Uint8Array(hb);
  let diff = va.length ^ vb.length;
  for (let i = 0; i < Math.min(va.length, vb.length); i += 1) diff |= va[i] ^ vb[i];
  return diff === 0;
}

function page(title: string, body: string, status: number) {
  return new NextResponse(
    `<!doctype html><meta charset="utf-8"><title>${title}</title>
     <body style="font-family:ui-sans-serif,system-ui,sans-serif;max-width:34rem;margin:12vh auto;padding:0 1.5rem;color:#111;line-height:1.6">
     <h1 style="font-size:1.25rem;font-weight:600">${title}</h1>${body}</body>`,
    { status, headers: { "content-type": "text/html; charset=utf-8" } },
  );
}

export async function proxy(request: NextRequest) {
  if (!crmReady()) {
    return page(
      "CRM not configured",
      `<p>Two settings are missing on this deployment: <code>DATABASE_URL</code> and <code>CRM_PASSWORD</code>.</p>
       <p>Until they are set, inquiries reach the inbox by email only.</p>`,
      503,
    );
  }

  const header = request.headers.get("authorization") ?? "";
  const [scheme, token] = header.split(" ");
  if (scheme === "Basic" && token) {
    let decoded = "";
    try {
      decoded = atob(token);
    } catch {
      decoded = "";
    }
    const cut = decoded.indexOf(":");
    const user = cut >= 0 ? decoded.slice(0, cut) : "";
    const pass = cut >= 0 ? decoded.slice(cut + 1) : "";
    if ((await same(user, crmUser())) && (await same(pass, crmPassword()))) {
      return NextResponse.next();
    }
  }

  return new NextResponse("Authentication required.", {
    status: 401,
    headers: { "www-authenticate": 'Basic realm="Mugeniki studio", charset="UTF-8"' },
  });
}