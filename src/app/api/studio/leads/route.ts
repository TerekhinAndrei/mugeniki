import { NextResponse } from "next/server";
import { getLead, listLeads, updateLead } from "@/lib/crm/store";
import { LEAD_STATUSES, type LeadStatus } from "@/lib/crm/types";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  const url = new URL(req.url);
  const leads = await listLeads({
    q: url.searchParams.get("q") ?? undefined,
    status: url.searchParams.get("status") ?? undefined,
  });
  return NextResponse.json({ count: leads.length, leads });
}

export async function PATCH(req: Request) {
  let body: { id?: string; status?: string; notes?: string };
  try {
    body = (await req.json()) as typeof body;
  } catch {
    return NextResponse.json({ error: "invalid_json" }, { status: 400 });
  }

  if (!body.id) return NextResponse.json({ error: "id_required" }, { status: 400 });
  if (body.status && !LEAD_STATUSES.includes(body.status as LeadStatus)) {
    return NextResponse.json({ error: "unknown_status" }, { status: 400 });
  }
  if (!body.status && typeof body.notes !== "string") {
    return NextResponse.json({ error: "nothing_to_change" }, { status: 400 });
  }

  const before = await getLead(body.id);
  if (!before) return NextResponse.json({ error: "not_found" }, { status: 404 });

  const after = await updateLead(body.id, {
    status: body.status as LeadStatus | undefined,
    notes: body.notes,
  });
  return NextResponse.json({ ok: true, lead: after });
}