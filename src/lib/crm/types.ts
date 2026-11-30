export type LeadStatus = "new" | "qualifying" | "quoted" | "won" | "lost" | "spam";

export const LEAD_STATUSES: LeadStatus[] = ["new", "qualifying", "quoted", "won", "lost", "spam"];

export type Lead = {
  id: string;
  at: string;
  company: string;
  name: string;
  email: string;
  industry: string;
  interests: string[];
  quantity: string;
  market: string;
  deadline: string;
  compliance: string[];
  message: string;
  page: string;
  status: LeadStatus;
  notes: string;
  updated: string;
};

export type NewLead = Omit<Lead, "id" | "status" | "notes" | "updated">;