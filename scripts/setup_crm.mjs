#!/usr/bin/env node
/**
 * Полная настройка CRM на mugeniki.com по одному токену Vercel.
 *
 *   VERCEL_TOKEN=... node scripts/setup_crm.mjs            # проверить, что видно
 *   VERCEL_TOKEN=... node scripts/setup_crm.mjs --apply    # создать базу и прописать переменные
 *
 * Что делает: находит проект mugeniki, создаёт Postgres-хранилище (Vercel Marketplace),
 * достаёт строку подключения и ключ, прописывает DATABASE_URL и CRM_PASSWORD
 * в переменные проекта для production, затем печатает, что осталось.
 * Пароль студии генерируется здесь же и сохраняется в cache/scratch/crm-password.txt.
 */
import { randomBytes } from "node:crypto";
import { promises as fs } from "node:fs";
import path from "node:path";

const TOKEN = process.env.VERCEL_TOKEN;
const APPLY = process.argv.includes("--apply");
const PROJECT = process.env.VERCEL_PROJECT || "mugeniki";
const API = "https://api.vercel.com";

if (!TOKEN) {
  console.error("Нет VERCEL_TOKEN в окружении.");
  process.exit(2);
}

async function api(method, pathname, body, query = {}) {
  const url = new URL(API + pathname);
  for (const [k, v] of Object.entries(query)) if (v) url.searchParams.set(k, v);
  const res = await fetch(url, {
    method,
    headers: { authorization: `Bearer ${TOKEN}`, "content-type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let json = null;
  try {
    json = text ? JSON.parse(text) : null;
  } catch {
    json = { raw: text.slice(0, 400) };
  }
  return { ok: res.ok, status: res.status, json };
}

function die(msg) {
  console.error("✗", msg);
  process.exit(1);
}

const me = await api("GET", "/v2/user");
if (!me.ok) die(`токен не принят (${me.status}): ${JSON.stringify(me.json).slice(0, 200)}`);
console.log("✓ пользователь:", me.json.user?.username || me.json.user?.email);

let teamId = process.env.VERCEL_TEAM_ID || "";
if (!teamId) {
  const teams = await api("GET", "/v2/teams");
  const list = teams.json?.teams ?? [];
  if (list.length) {
    console.log("  команды:", list.map((t) => `${t.slug} (${t.id})`).join(", "));
  }
}

async function findProject(idOrName) {
  const q = teamId ? { teamId } : {};
  const direct = await api("GET", `/v9/projects/${encodeURIComponent(idOrName)}`, null, q);
  if (direct.ok) return direct.json;
  const all = await api("GET", "/v9/projects", null, { ...q, limit: "100" });
  if (!all.ok) return null;
  return (all.json.projects ?? []).find((p) => p.name === idOrName) ?? null;
}

const project = await findProject(PROJECT);
if (!project) die(`проект «${PROJECT}» не найден; укажите VERCEL_PROJECT и VERCEL_TEAM_ID`);
teamId = project.accountId || teamId;
console.log(`✓ проект: ${project.name} (${project.id})`);

const existing = await api("GET", `/v9/projects/${project.id}/env`, null, teamId ? { teamId } : {});
const keys = new Set((existing.json?.envs ?? []).map((e) => e.key));
console.log("  переменные сейчас:", [...keys].join(", ") || "нет");

if (!APPLY) {
  console.log("\nЭто проверка. Запустите с --apply, чтобы создать базу и прописать переменные.");
  process.exit(0);
}

/* ---------------------------------------------------------------- хранилище */
let databaseUrl = process.env.DATABASE_URL || "";

if (!databaseUrl) {
  // Vercel Marketplace: интеграция Neon/Postgres. Создание через публичный API
  // доступно не всем аккаунтам, поэтому пробуем и честно сообщаем результат.
  const tries = [
    { pathname: "/v1/storage/stores", body: { name: "mugeniki-crm", type: "postgres", region: "fra1" } },
    { pathname: "/v1/integrations/storage/stores", body: { name: "mugeniki-crm", type: "postgres", region: "fra1" } },
  ];
  for (const t of tries) {
    const r = await api("POST", t.pathname, t.body, teamId ? { teamId } : {});
    if (r.ok) {
      databaseUrl =
        r.json?.env?.DATABASE_URL ||
        r.json?.connectionString ||
        r.json?.store?.env?.DATABASE_URL ||
        "";
      if (databaseUrl) {
        console.log("✓ хранилище создано через", t.pathname);
        break;
      }
      console.log("· хранилище создано, но строку подключения API не отдал:", JSON.stringify(r.json).slice(0, 200));
    } else if (![404, 400, 403].includes(r.status)) {
      console.log(`· ${t.pathname}: ${r.status}`);
    }
  }
}

if (!databaseUrl) {
  console.error(
    "\n✗ Строку подключения получить автоматически не удалось.\n" +
      "  Нужен DATABASE_URL: создайте Postgres в панели Vercel (Storage → Create Database),\n" +
      "  либо пришлите готовую строку — остальное скрипт сделает сам.",
  );
  process.exit(1);
}

/* ----------------------------------------------------------------- переменные */
const passwordFile = path.join(process.cwd(), "cache", "scratch", "crm-password.txt");
let password = process.env.CRM_PASSWORD || "";
if (!password) {
  password = randomBytes(18).toString("base64url");
  await fs.mkdir(path.dirname(passwordFile), { recursive: true });
  await fs.writeFile(passwordFile, password + "\n", { mode: 0o600 });
  console.log("✓ пароль студии записан в", passwordFile);
}

async function setEnv(key, value) {
  if (keys.has(key)) {
    const list = existing.json.envs.filter((e) => e.key === key);
    for (const e of list) {
      const r = await api("PATCH", `/v9/projects/${project.id}/env/${e.id}`, { value }, teamId ? { teamId } : {});
      console.log(r.ok ? `✓ ${key} обновлена` : `✗ ${key}: ${r.status} ${JSON.stringify(r.json).slice(0, 160)}`);
    }
    return;
  }
  const r = await api(
    "POST",
    `/v10/projects/${project.id}/env`,
    { key, value, type: "encrypted", target: ["production", "preview", "development"] },
    teamId ? { teamId } : {},
  );
  console.log(r.ok ? `✓ ${key} добавлена` : `✗ ${key}: ${r.status} ${JSON.stringify(r.json).slice(0, 160)}`);
}

await setEnv("DATABASE_URL", databaseUrl);
await setEnv("CRM_PASSWORD", password);

console.log("\nГотово. Перезапустите деплой (git commit --allow-empty && git push) и проверьте /studio.");