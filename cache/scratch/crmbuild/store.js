"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.storeKind = void 0;
exports.createLead = createLead;
exports.listLeads = listLeads;
exports.getLead = getLead;
exports.updateLead = updateLead;
exports.toCsv = toCsv;
const node_crypto_1 = require("node:crypto");
const node_fs_1 = require("node:fs");
const node_path_1 = __importDefault(require("node:path"));
/**
 * Хранилище заявок. Два адаптера:
 *   - Postgres (DATABASE_URL) — боевой, база внутри проекта на Vercel/Neon;
 *   - файл (CRM_FILE_DIR) — локальная разработка, чтобы проверять CRM без базы.
 * Ни база, ни файл не настроены → CRM выключена, заявка уходит только письмом.
 */
var config_1 = require("./config");
Object.defineProperty(exports, "storeKind", { enumerable: true, get: function () { return config_1.storeKind; } });
const config_2 = require("./config");
function conn() {
    return process.env.DATABASE_URL || process.env.POSTGRES_URL || null;
}
let pool = null;
let schemaReady = false;
async function pg() {
    if (pool)
        return pool;
    const { Pool } = await Promise.resolve().then(() => __importStar(require("pg")));
    const created = new Pool({
        connectionString: conn(),
        ssl: conn().includes("sslmode=require") || process.env.PGSSL === "1" ? { rejectUnauthorized: false } : undefined,
        max: 3,
    });
    pool = created;
    return pool;
}
async function pgReady() {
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
function rowToLead(r) {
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
        status: (r.status ?? "new"),
        notes: r.notes ?? "",
        updated: new Date(r.updated).toISOString(),
    };
}
function filePath() {
    return node_path_1.default.join(process.env.CRM_FILE_DIR, "leads.json");
}
async function fileRead() {
    try {
        return JSON.parse(await node_fs_1.promises.readFile(filePath(), "utf8"));
    }
    catch {
        return { leads: [] };
    }
}
async function fileWrite(db) {
    await node_fs_1.promises.mkdir(node_path_1.default.dirname(filePath()), { recursive: true });
    await node_fs_1.promises.writeFile(filePath(), JSON.stringify(db, null, 2), "utf8");
}
/* ------------------------------------------------------------------- public */
async function createLead(input) {
    const now = new Date().toISOString();
    const lead = {
        ...input,
        id: (0, node_crypto_1.randomUUID)(),
        status: "new",
        notes: "",
        updated: now,
    };
    if ((0, config_2.storeKind)() === "postgres") {
        const p = await pgReady();
        await p.query(`insert into leads (id, at, company, name, email, industry, interests, quantity, market, deadline, compliance, message, page, status, notes, updated)
       values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16)`, [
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
        ]);
        return lead;
    }
    if ((0, config_2.storeKind)() === "file") {
        const db = await fileRead();
        db.leads.unshift(lead);
        await fileWrite(db);
        return lead;
    }
    throw new Error("crm_not_configured");
}
async function listLeads(opts = {}) {
    if ((0, config_2.storeKind)() === "postgres") {
        const p = await pgReady();
        const where = [];
        const args = [];
        if (opts.status && opts.status !== "all") {
            args.push(opts.status);
            where.push(`status = $${args.length}`);
        }
        if (opts.q) {
            args.push(`%${opts.q.toLowerCase()}%`);
            where.push(`(lower(company) like $${args.length} or lower(name) like $${args.length} or lower(email) like $${args.length} or lower(message) like $${args.length})`);
        }
        const { rows } = await p.query(`select * from leads ${where.length ? "where " + where.join(" and ") : ""} order by at desc limit 500`, args);
        return rows.map(rowToLead);
    }
    if ((0, config_2.storeKind)() === "file") {
        const db = await fileRead();
        let rows = db.leads;
        if (opts.status && opts.status !== "all")
            rows = rows.filter((l) => l.status === opts.status);
        if (opts.q) {
            const q = opts.q.toLowerCase();
            rows = rows.filter((l) => [l.company, l.name, l.email, l.message].join(" ").toLowerCase().includes(q));
        }
        return rows;
    }
    return [];
}
async function getLead(id) {
    if ((0, config_2.storeKind)() === "postgres") {
        const p = await pgReady();
        const { rows } = await p.query(`select * from leads where id = $1`, [id]);
        return rows[0] ? rowToLead(rows[0]) : null;
    }
    if ((0, config_2.storeKind)() === "file") {
        const db = await fileRead();
        return db.leads.find((l) => l.id === id) ?? null;
    }
    return null;
}
async function updateLead(id, patch) {
    const now = new Date().toISOString();
    if ((0, config_2.storeKind)() === "postgres") {
        const p = await pgReady();
        const sets = [];
        const args = [];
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
        const { rows } = await p.query(`update leads set ${sets.join(", ")} where id = $${args.length} returning *`, args);
        return rows[0] ? rowToLead(rows[0]) : null;
    }
    if ((0, config_2.storeKind)() === "file") {
        const db = await fileRead();
        const lead = db.leads.find((l) => l.id === id);
        if (!lead)
            return null;
        if (patch.status)
            lead.status = patch.status;
        if (typeof patch.notes === "string")
            lead.notes = patch.notes;
        lead.updated = now;
        await fileWrite(db);
        return lead;
    }
    return null;
}
function toCsv(leads) {
    const cols = [
        "at", "status", "company", "name", "email", "industry", "interests", "quantity",
        "market", "deadline", "compliance", "message", "page", "notes", "id",
    ];
    const cell = (v) => {
        const s = Array.isArray(v) ? v.join("; ") : String(v ?? "");
        return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    };
    return [cols.join(","), ...leads.map((l) => cols.map((c) => cell(l[c])).join(","))].join("\n");
}
