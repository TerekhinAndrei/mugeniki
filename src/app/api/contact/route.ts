import { Resend } from "resend";
import { NextResponse } from "next/server";
import { createLead, storeKind } from "@/lib/crm/store";

export const runtime = "nodejs";

const TO = process.env.INQUIRY_TO || "info@terekhindt.com";
const FROM = process.env.INQUIRY_FROM || "Mugeniki Website <onboarding@resend.dev>";

type Payload = {
  company?: string;
  name?: string;
  email?: string;
  industry?: string;
  interests?: string[];
  quantity?: string;
  market?: string;
  deadline?: string;
  compliance?: string[];
  message?: string;
  page?: string;
  website?: string;
};

function esc(v: unknown): string {
  return String(v ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function row(label: string, value: string): string {
  return `<tr><td style="padding:12px 0;border-bottom:1px solid #e0e0e0;color:#6b6b6b;font-size:12px;width:150px;vertical-align:top">${label}</td><td style="padding:12px 0;border-bottom:1px solid #e0e0e0;font-size:14px">${value}</td></tr>`;
}

async function archive(payload: Payload, at: string) {
  const url = process.env.INQUIRY_WEBHOOK;
  if (!url) return null;
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        at,
        company: payload.company ?? "",
        name: payload.name ?? "",
        email: payload.email ?? "",
        industry: payload.industry ?? "",
        interests: (payload.interests ?? []).join(", "),
        quantity: payload.quantity ?? "",
        market: payload.market ?? "",
        deadline: payload.deadline ?? "",
        compliance: (payload.compliance ?? []).join(", "),
        message: payload.message ?? "",
        page: payload.page ?? "",
      }),
    });
    return res.ok ? "saved" : `failed:${res.status}`;
  } catch (err) {
    console.error("Archive webhook error:", err);
    return "failed:network";
  }
}

export async function POST(req: Request) {
  let body: Payload;
  try {
    body = (await req.json()) as Payload;
  } catch {
    return NextResponse.json({ error: "Invalid request" }, { status: 400 });
  }

  // Honeypot: real visitors never fill a hidden field.
  if (body.website && body.website.trim() !== "") {
    return NextResponse.json({ ok: true });
  }

  const email = (body.email ?? "").trim();
  const name = (body.name ?? "").trim();
  const company = (body.company ?? "").trim();
  const message = (body.message ?? "").trim();

  if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
    return NextResponse.json({ error: "A valid email address is required." }, { status: 400 });
  }
  if (!name || !company) {
    return NextResponse.json({ error: "Name and company are required." }, { status: 400 });
  }

  const at = new Date().toISOString();
  const interestList = (body.interests ?? []).length ? body.interests!.join(", ") : "—";
  const complianceList = (body.compliance ?? []).length ? body.compliance!.join(", ") : "—";

  // 1. Сначала заявка ложится в закрытую CRM на сайте.
  let stored: "crm" | "none" | "failed" = "none";
  if (storeKind() !== "none") {
    try {
      await createLead({
        at,
        company,
        name,
        email,
        industry: body.industry ?? "",
        interests: body.interests ?? [],
        quantity: body.quantity ?? "",
        market: body.market ?? "",
        deadline: body.deadline ?? "",
        compliance: body.compliance ?? [],
        message,
        page: body.page ?? "",
      });
      stored = "crm";
    } catch (err) {
      console.error("CRM write error:", err);
      stored = "failed";
    }
  }

  // 2. Резерв: пока CRM не настроена, заявка уходит в старый веб-хук, если он задан.
  const archived = stored === "crm" ? "saved" : await archive(body, at);

  const resend = new Resend(process.env.RESEND_API_KEY);
  const { error } = await resend.emails.send({
    from: FROM,
    to: TO,
    replyTo: email,
    subject: `New inquiry: ${company} (${body.market || "market n/a"})`,
    html: `
      <div style="font-family:sans-serif;max-width:620px;margin:0 auto;color:#1a1a1a">
        <p style="font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#6b6b6b;margin-bottom:24px">
          Mugeniki — New Inquiry
        </p>
        <table style="width:100%;border-collapse:collapse">
          ${row("Company", esc(company))}
          ${row("Name", esc(name))}
          ${row("Email", `<a href="mailto:${esc(email)}" style="color:#0a0a0a">${esc(email)}</a>`)}
          ${row("Industry", esc(body.industry || "—"))}
          ${row("Looking for", esc(interestList))}
          ${row("Quantity", esc(body.quantity || "—"))}
          ${row("Market", esc(body.market || "—"))}
          ${row("Deadline", esc(body.deadline || "—"))}
          ${row("Compliance", esc(complianceList))}
          ${row("Sent from page", esc(body.page || "—"))}
          <tr><td style="padding:12px 0;color:#6b6b6b;font-size:12px;vertical-align:top">Message</td><td style="padding:12px 0;font-size:14px;line-height:1.7">${esc(message || "—").replace(/\n/g, "<br/>")}</td></tr>
        </table>
        <p style="margin-top:28px;font-size:12px;color:#6b6b6b">Received ${esc(at)}${archived ? ` · archive: ${esc(archived)}` : ""}</p>
      </div>
    `,
  });

  if (error) {
    console.error("Resend error:", error);
    if (stored === "crm") {
      // Заявка уже в CRM — она не потеряна, даже если письмо не ушло.
      return NextResponse.json({ ok: true, delivered: "crm" });
    }
    if (archived === "saved") {
      return NextResponse.json({ ok: true, delivered: "archive" });
    }
    return NextResponse.json({ error: "We could not deliver the inquiry. Please write to info@terekhindt.com." }, { status: 500 });
  }

  return NextResponse.json({ ok: true, delivered: "email", stored, archive: archived });
}