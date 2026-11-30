import { randomUUID } from "node:crypto";
import { promises as fs } from "node:fs";
import path from "node:path";
import type { Lead, LeadStatus, NewLead } from "./types";

/**
 * Хранилище заявок. Два адаптера:
 *   - Postgres (DATABASE_URL) — боевой, база внутри проекта на Vercel/Neon;
 *   - файл (CRM_FILE_DIR) — локальная разработка, чтобы проверять CRM без базы.
 * Ни база, ни файл не настроены → CRM выключена, заявка уходит только письмом.
 */

export { storeKind } from "./config";
export type { StoreKind } from "./config";

import { storeKind } from "./config";

function conn(): string | null {
  return process.env.DATABASE_URL || process.env.POSTGRES_URL || null;
}

/* ------------------------------------------------------------------ postgres */
type PgPool = { query: (text: string, values?: unknown[]) => Promise<{ rows: any[] }> };

let pool: PgPool | null = null;
let schemaReady = false;

async function pg(): Promise<PgPool> {
  if (pool) return pool;
  const { Pool } = await import("pg");
  const created = new Pool({
    connectionString: conn()!,
    ssl: conn()!.includes("sslmode=require") || process.env.PGSSL === "1" ? { rejectUnauthorized: false } : undefined,
    max: 3,
  });
  pool = created as unknown as PgPool;
  return pool;
}

async function pgReady(): Promise<PgPool> {
  const p = await pg();
  if (!schemaReady) {
    await p.query(`
      create table if not exists leads (
        id text primary key,
        at timestamptz not null,
        company text not null default '',
        name text not null default '',
        email text not null,
        industry text not null default '',
        interests text[] not null default '{}',
        quantity text not null default '',
        market text not null default '',
        deadline text not null default '',
        compliance text[] not null default '{}',
        message text not null default '',
        page text not null default '',
        status text not null default 'new',
        notes text not null default '',
        updated timestamptz not null default now()
      )
    `);
    await p.query(`create index if not exists leads_at_idx on leads (at desc)`);
    schemaReady = true;
  }
  return p;
}

function rowToLead(r: any): Lead {
  return {
    id: r.id,
    at: new Date(r.at).toISOString(),
    company: r.company ?? "",
    name: r.name ?? "",
    email: r.email ?? "",
    industry: r.industry ?? "",
    interests: r.interests ?? [],
    quantity: r.quantity ?? "",
    market: r.market ?? "",
    deadline: r.deadline ?? "",
    compliance: r.compliance ?? [],
    message: r.message ?? "",
    page: r.page ?? "",
    status: (r.status ?? "new") as LeadStatus,
    notes: r.notes ?? "",
    updated: new Date(r.updated).toISOString(),
  };
}

/* ---------------------------------------------------------------------- file */
type FileDb = { leads: Lead[] };

function filePath(): string {
  return path.join(process.env.CRM_FILE_DIR!, "leads.json");
}

async function fileRead(): Promise<FileDb> {
  try {
    return JSON.parse(await fs.readFile(filePath(), "utf8")) as FileDb;
  } catch {
    return { leads: [] };
  }
}

async function fileWrite(db: FileDb): Promise<void> {
  await fs.mkdir(path.dirname(filePath()), { recursive: true });
  await fs.writeFile(filePath(), JSON.stringify(db, null, 2), "utf8");
}

/* ------------------------------------------------------------------- public */
export async function createLead(input: NewLead): Promise<Lead> {
  const now = new Date().toISOString();
  const lead: Lead = {
    ...input,
    id: randomUUID(),
    status: "new",
    notes: "",
    updated: now,
  };

  if (storeKind() === "postgres") {
    const p = await pgReady();
    await p.query(
      `insert into leads (id, at, company, name, email, industry, interests, quantity, market, deadline, compliance, message, page, status, notes, updated)
       values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16)`,
      [
        lead.id,
        lead.at,
        lead.company,
        lead.name,
        lead.email,
        lead.industry,
        lead.interests,
        lead.quantity,
        lead.market,
        lead.deadline,
        lead.compliance,
        lead.message,
        lead.page,
        lead.status,
        lead.notes,
        lead.updated,
      ],
    );
    return lead;
  }

  if (storeKind() === "file") {
    const db = await fileRead();
    db.leads.unshift(lead);
    await fileWrite(db);
    return lead;
  }

  throw new Error("crm_not_configured");
}

export async function listLeads(opts: { q?: string; status?: string } = {}): Promise<Lead[]> {
  if (storeKind() === "postgres") {
    const p = await pgReady();
    const where: string[] = [];
    const args: unknown[] = [];
    if (opts.status && opts.status !== "all") {
      args.push(opts.status);
      where.push(`status = $${args.length}`);
    }
    if (opts.q) {
      args.push(`%${opts.q.toLowerCase()}%`);
      where.push(
        `(lower(company) like $${args.length} or lower(name) like $${args.length} or lower(email) like $${args.length} or lower(message) like $${args.length})`,
      );
    }
    const { rows } = await p.query(
      `select * from leads ${where.length ? "where " + where.join(" and ") : ""} order by at desc limit 500`,
      args,
    );
    return rows.map(rowToLead);
  }

  if (storeKind() === "file") {
    const db = await fileRead();
    let rows = db.leads;
    if (opts.status && opts.status !== "all") rows = rows.filter((l) => l.status === opts.status);
    if (opts.q) {
      const q = opts.q.toLowerCase();
      rows = rows.filter((l) =>
        [l.company, l.name, l.email, l.message].join(" ").toLowerCase().includes(q),
      );
    }
    return rows;
  }

  return [];
}

export async function getLead(id: string): Promise<Lead | null> {
  if (storeKind() === "postgres") {
    const p = await pgReady();
    const { rows } = await p.query(`select * from leads where id = $1`, [id]);
    return rows[0] ? rowToLead(rows[0]) : null;
  }
  if (storeKind() === "file") {
    const db = await fileRead();
    return db.leads.find((l) => l.id === id) ?? null;
  }
  return null;
}

export async function updateLead(
  id: string,
  patch: { status?: LeadStatus; notes?: string },
): Promise<Lead | null> {
  const now = new Date().toISOString();
  if (storeKind() === "postgres") {
    const p = await pgReady();
    const sets: string[] = [];
    const args: unknown[] = [];
    if (patch.status) {
      args.push(patch.status);
      sets.push(`status = $${args.length}`);
    }
    if (typeof patch.notes === "string") {
      args.push(patch.notes);
      sets.push(`notes = $${args.length}`);
    }
    args.push(now);
    sets.push(`updated = $${args.length}`);
    args.push(id);
    const { rows } = await p.query(
      `update leads set ${sets.join(", ")} where id = $${args.length} returning *`,
      args,
    );
    return rows[0] ? rowToLead(rows[0]) : null;
  }
  if (storeKind() === "file") {
    const db = await fileRead();
    const lead = db.leads.find((l) => l.id === id);
    if (!lead) return null;
    if (patch.status) lead.status = patch.status;
    if (typeof patch.notes === "string") lead.notes = patch.notes;
    lead.updated = now;
    await fileWrite(db);
    return lead;
  }
  return null;
}

export function toCsv(leads: Lead[]): string {
  const cols: (keyof Lead)[] = [
    "at", "status", "company", "name", "email", "industry", "interests", "quantity",
    "market", "deadline", "compliance", "message", "page", "notes", "id",
  ];
  const cell = (v: unknown) => {
    const s = Array.isArray(v) ? v.join("; ") : String(v ?? "");
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return [cols.join(","), ...leads.map((l) => cols.map((c) => cell(l[c])).join(","))].join("\n");
}