/**
 * Проверка хранилища заявок без HTTP: create → list → update → csv → поиск.
 * Запуск: node scripts/test_crm_store.mjs (после tsc -p tsconfig.crmtest.json)
 */
import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import path from "node:path";

process.env.CRM_FILE_DIR = path.join(process.cwd(), "cache", "scratch", "crm-test");
await fs.rm(process.env.CRM_FILE_DIR, { recursive: true, force: true });

const store = await import("../cache/scratch/crmbuild/store.js");

assert.equal(store.storeKind(), "file", "адаптер должен быть файловым");

const a = await store.createLead({
  at: new Date(Date.now() - 3600_000).toISOString(),
  company: "Hotel Adlon Berlin",
  name: "Anna Weber",
  email: "a.weber@example.de",
  industry: "Hotel",
  interests: ["Tableware", "Lacquerware"],
  quantity: "300–600 per SKU",
  market: "Germany",
  deadline: "Q2 2027",
  compliance: ["EU 1935/2004"],
  message: "Need dinnerware for 120 rooms.\nSamples please.",
  page: "/wholesale",
});
assert.ok(a.id && a.status === "new", "заявка создаётся со статусом new");

const b = await store.createLead({
  at: new Date(Date.now() - 1800_000).toISOString(),
  company: "Atelier Nord",
  name: "Lars Holm",
  email: "lars@example.fr",
  industry: "Design studio",
  interests: ["Corporate gifting"],
  quantity: "1200 units",
  market: "France",
  deadline: "",
  compliance: [],
  message: "Gift set for clients.",
  page: "/corporate-gifting",
});

const all = await store.listLeads();
assert.equal(all.length, 2, "в списке обе заявки");
assert.equal(all[0].id, b.id, "сначала свежая");

const filtered = await store.listLeads({ status: "new" });
assert.equal(filtered.length, 2, "фильтр по статусу работает");

const found = await store.listLeads({ q: "adlon" });
assert.equal(found.length, 1, "поиск по компании нечувствителен к регистру");

const updated = await store.updateLead(a.id, { status: "qualifying", notes: "Call back Tuesday" });
assert.equal(updated.status, "qualifying");
assert.equal(updated.notes, "Call back Tuesday");
assert.ok(updated.updated >= updated.at, "дата изменения обновилась");

const missing = await store.updateLead("no-such-id", { status: "won" });
assert.equal(missing, null, "несуществующая заявка не меняется");

const csv = store.toCsv(await store.listLeads());
assert.ok(csv.startsWith("at,status,company"), "CSV: заголовок на месте");
assert.ok(csv.includes("Hotel Adlon Berlin") && csv.includes("Atelier Nord"), "CSV: обе заявки внутри");
assert.ok(csv.includes('"Need dinnerware for 120 rooms.'), "многострочный текст экранирован");

const onDisk = JSON.parse(await fs.readFile(path.join(process.env.CRM_FILE_DIR, "leads.json"), "utf8"));
assert.equal(onDisk.leads.length, 2, "данные лежат на диске");

console.log("CRM store: 12 проверок пройдено");
console.log(JSON.stringify({ leads: onDisk.leads.map((l) => [l.company, l.status, l.notes]) }, null, 1));