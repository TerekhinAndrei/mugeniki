/** Настройки CRM, читаемые и прокси-слоем, и сервером (без node:fs). */
export type StoreKind = "postgres" | "file" | "none";

export function storeKind(): StoreKind {
  if (process.env.DATABASE_URL || process.env.POSTGRES_URL) return "postgres";
  if (process.env.CRM_FILE_DIR) return "file";
  return "none";
}

export function crmUser(): string {
  return process.env.CRM_USER || "mugeniki";
}

export function crmPassword(): string {
  return process.env.CRM_PASSWORD || "";
}

export function crmReady(): boolean {
  return crmPassword().length >= 8 && storeKind() !== "none";
}