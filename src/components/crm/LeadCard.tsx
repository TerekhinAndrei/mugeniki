"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import type { Lead, LeadStatus } from "@/lib/crm/types";
import { LEAD_STATUSES } from "@/lib/crm/types";

const LABEL: Record<LeadStatus, string> = {
  new: "New",
  qualifying: "Qualifying",
  quoted: "Quoted",
  won: "Won",
  lost: "Lost",
  spam: "Spam",
};

const TONE: Record<LeadStatus, string> = {
  new: "bg-[#1a1a1a] text-white",
  qualifying: "bg-[#e8e2d5] text-[#1a1a1a]",
  quoted: "bg-[#d9c9a3] text-[#1a1a1a]",
  won: "bg-[#2f4a32] text-white",
  lost: "bg-[#e5e5e5] text-[#6b6b6b]",
  spam: "bg-[#f3e4e4] text-[#8a3a3a]",
};

export function LeadCard({ lead }: { lead: Lead }) {
  const router = useRouter();
  const [pending, start] = useTransition();
  const [status, setStatus] = useState<LeadStatus>(lead.status);
  const [notes, setNotes] = useState(lead.notes);
  const [saved, setSaved] = useState<"idle" | "ok" | "err">("idle");

  async function save(patch: { status?: LeadStatus; notes?: string }) {
    const res = await fetch("/api/studio/leads", {
      method: "PATCH",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ id: lead.id, ...patch }),
    });
    setSaved(res.ok ? "ok" : "err");
    if (res.ok) start(() => router.refresh());
    setTimeout(() => setSaved("idle"), 2000);
  }

  const when = new Date(lead.at).toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

  return (
    <article className="border border-[#e0ddd6] bg-white">
      <header className="flex flex-wrap items-center gap-3 border-b border-[#efede8] px-5 py-4">
        <span className={`px-2.5 py-1 text-[10px] uppercase tracking-[0.14em] ${TONE[status]}`}>
          {LABEL[status]}
        </span>
        <span className="text-sm font-medium text-[#1a1a1a]">{lead.company || "—"}</span>
        <span className="text-sm text-[#6b6b6b]">{lead.name}</span>
        <span className="ml-auto text-xs text-[#9a958c]">{when}</span>
      </header>

      <div className="grid gap-4 px-5 py-4 sm:grid-cols-[1fr_auto]">
        <dl className="grid grid-cols-2 gap-x-6 gap-y-2 text-sm">
          <Field label="Email">
            <a href={`mailto:${lead.email}`} className="underline decoration-[#c9c4ba]">
              {lead.email}
            </a>
          </Field>
          <Field label="Market">{lead.market || "—"}</Field>
          <Field label="Industry">{lead.industry || "—"}</Field>
          <Field label="Quantity">{lead.quantity || "—"}</Field>
          <Field label="Looking for">{lead.interests.join(", ") || "—"}</Field>
          <Field label="Compliance">{lead.compliance.join(", ") || "—"}</Field>
          <Field label="Deadline">{lead.deadline || "—"}</Field>
          <Field label="From page">{lead.page || "—"}</Field>
        </dl>

        <div className="flex flex-row items-start gap-2 sm:flex-col">
          <select
            value={status}
            disabled={pending}
            onChange={(e) => {
              const next = e.target.value as LeadStatus;
              setStatus(next);
              void save({ status: next });
            }}
            className="border border-[#dcd8cf] bg-white px-3 py-2 text-xs uppercase tracking-[0.1em]"
            aria-label="Lead status"
          >
            {LEAD_STATUSES.map((s) => (
              <option key={s} value={s}>
                {LABEL[s]}
              </option>
            ))}
          </select>
          <span className="text-[11px] text-[#9a958c]">
            {saved === "ok" ? "saved" : saved === "err" ? "not saved" : ""}
          </span>
        </div>
      </div>

      {lead.message ? (
        <p className="whitespace-pre-line border-t border-[#efede8] px-5 py-4 text-sm leading-relaxed text-[#3a3a3a]">
          {lead.message}
        </p>
      ) : null}

      <div className="border-t border-[#efede8] px-5 py-4">
        <label className="text-[10px] uppercase tracking-[0.14em] text-[#9a958c]" htmlFor={`notes-${lead.id}`}>
          Internal notes
        </label>
        <textarea
          id={`notes-${lead.id}`}
          value={notes}
          rows={2}
          onChange={(e) => setNotes(e.target.value)}
          onBlur={() => notes !== lead.notes && void save({ notes })}
          placeholder="What was said, what to send next"
          className="mt-2 w-full resize-y border border-[#dcd8cf] px-3 py-2 text-sm"
        />
      </div>
    </article>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <dt className="text-[10px] uppercase tracking-[0.14em] text-[#9a958c]">{label}</dt>
      <dd className="mt-0.5 text-[#1a1a1a]">{children}</dd>
    </div>
  );
}