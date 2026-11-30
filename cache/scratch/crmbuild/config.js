"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.storeKind = storeKind;
exports.crmUser = crmUser;
exports.crmPassword = crmPassword;
exports.crmReady = crmReady;
function storeKind() {
    if (process.env.DATABASE_URL || process.env.POSTGRES_URL)
        return "postgres";
    if (process.env.CRM_FILE_DIR)
        return "file";
    return "none";
}
function crmUser() {
    return process.env.CRM_USER || "mugeniki";
}
function crmPassword() {
    return process.env.CRM_PASSWORD || "";
}
function crmReady() {
    return crmPassword().length >= 8 && storeKind() !== "none";
}
