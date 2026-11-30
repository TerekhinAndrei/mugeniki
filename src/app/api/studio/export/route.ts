import { listLeads, toCsv } from "@/lib/crm/store";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  const url = new URL(req.url);
  const leads = await listLeads({
    q: url.searchParams.get("q") ?? undefined,
    status: url.searchParams.get("status") ?? undefined,
  });
  const stamp = new Date().toISOString().slice(0, 10);
  return new Response(toCsv(leads), {
    headers: {
      "content-type": "text/csv; charset=utf-8",
      "content-disposition": `attachment; filename="mugeniki-leads-${stamp}.csv"`,
      "cache-control": "no-store",
    },
  });
}