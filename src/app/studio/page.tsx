import type { Metadata } from "next";
import { listLeads } from "@/lib/crm/store";
import { LEAD_STATUSES, type LeadStatus } from "@/lib/crm/types";
import { LeadCard } from "@/components/crm/LeadCard";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Inquiries — Mugeniki studio",
  robots: { index: false, follow: false },
};

type Props = {
  searchParams: Promise<{ q?: string; status?: string }>;
};

export default async function StudioPage({ searchParams }: Props) {
  const params = await searchParams;
  const status = (params.status ?? "all") as LeadStatus | "all";
  const q = params.q ?? "";
  const leads = await listLeads({ q: q || undefined, status });

  const counts = await Promise.all(
    LEAD_STATUSES.map(async (s) => ({ s, n: (await listLeads({ status: s })).length })),
  );
  const total = counts.reduce((a, b) => a + b.n, 0);

  if (total === 0) {
    return <div className="mx-auto max-w-6xl px-6 py-16">
      <h1 className="text-2xl font-medium">No inquiries in the CRM</h1>
      <p className="mt-4 max-w-xl text-sm leading-relaxed text-[#6b6b6b]">
        The form on mugeniki.com writes every inquiry here first and sends the email second.
        This page is private: it answers only to the studio password set on the deployment.
      </p>
    </div>;
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-12">
      <header className="flex flex-wrap items-baseline justify-between gap-4 border-b border-[#e0ddd6] pb-6">
        <div>
          <h1 className="text-2xl font-medium">Inquiries</h1>
          <p className="mt-1 text-sm text-[#6b6b6b]">
            {total} {total === 1 ? "inquiry" : "inquiries"} · private to the studio
          </p>
        </div>
        <a
          href={`/api/studio/export${status !== "all" ? `?status=${status}` : q ? `?q=${encodeURIComponent(q)}` : ""}`}
          className="border border-[#1a1a1a] px-4 py-2 text-[10px] uppercase tracking-[0.14em] hover:bg-[#1a1a1a] hover:text-white"
        >
          Export CSV
        </a>
      </header>

      <div className="mt-6 flex flex-wrap items-center gap-2">
        <a
          href="/studio"
          className={`px-3 py-1.5 text-[10px] uppercase tracking-[0.12em] ${status === "all" ? "bg-[#1a1a1a] text-white" : "border border-[#dcd8cf]"}`}
        >
          All {total}
        </a>
        {counts.map(({ s, n }) => (
          <a
            key={s}
            href={`/studio?status=${s}`}
            className={`px-3 py-1.5 text-[10px] uppercase tracking-[0.12em] ${status === s ? "bg-[#1a1a1a] text-white" : "border border-[#dcd8cf]"}`}
          >
            {s} {n}
          </a>
        ))}

        <form action="/studio" className="ml-auto flex gap-2">
          {status !== "all" ? <input type="hidden" name="status" value={status} /> : null}
          <input
            type="search"
            name="q"
            defaultValue={q}
            placeholder="Search company, name, email"
            className="w-56 border border-[#dcd8cf] px-3 py-2 text-sm"
          />
          <button className="border border-[#1a1a1a] px-4 py-2 text-[10px] uppercase tracking-[0.14em]">
            Find
          </button>
        </form>
      </div>

      <div className="mt-6 space-y-4">
        {leads.length ? (
          leads.map((lead) => <LeadCard key={lead.id} lead={lead} />)
        ) : (
          <p className="border border-dashed border-[#dcd8cf] px-5 py-10 text-center text-sm text-[#6b6b6b]">
            Nothing matches this filter.
          </p>
        )}
      </div>
    </div>
  );
}