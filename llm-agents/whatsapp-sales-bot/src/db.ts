import { mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { DatabaseSync } from "node:sqlite";
import type Anthropic from "@anthropic-ai/sdk";
import { config } from "./config.js";

type MessageParam = Anthropic.Beta.BetaMessageParam;

export type LeadStatus =
  | "novo" // encontrado na prospecção, ainda não abordado
  | "abordado" // recebeu a primeira mensagem
  | "conversando"
  | "negociando"
  | "aguardando_pagamento"
  | "pagamento_em_analise" // cliente disse que pagou / mandou comprovante
  | "cliente" // pagamento confirmado por você
  | "perdido"
  | "optout"; // pediu para não receber mensagens — nunca mais contatar

export interface Lead {
  phone: string;
  name: string | null; // nome do contato (pushName do WhatsApp)
  business: string | null; // nome do negócio (Google Maps)
  category: string | null;
  address: string | null;
  rating: number | null;
  reviews: number | null;
  place_id: string | null;
  source: "google_maps" | "inbound" | "manual";
  status: LeadStatus;
  bot_paused: number; // 1 = humano assumiu a conversa
  notes: string | null; // JSON com briefing/observações coletados pelo agente
  created_at: string;
  last_contact_at: string | null;
}

export interface Order {
  id: number;
  phone: string;
  product_id: string;
  amount: number;
  method: "pix" | "cartao";
  status: "pendente" | "em_analise" | "pago" | "cancelado";
  created_at: string;
}

mkdirSync(dirname(config.DB_PATH), { recursive: true });
export const db = new DatabaseSync(config.DB_PATH);

db.exec(`
  PRAGMA journal_mode = WAL;
  CREATE TABLE IF NOT EXISTS leads (
    phone TEXT PRIMARY KEY,
    name TEXT, business TEXT, category TEXT, address TEXT,
    rating REAL, reviews INTEGER, place_id TEXT UNIQUE,
    source TEXT NOT NULL DEFAULT 'inbound',
    status TEXT NOT NULL DEFAULT 'novo',
    bot_paused INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_contact_at TEXT
  );
  CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL, -- JSON do conteúdo exatamente como enviado/recebido da API
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
  CREATE INDEX IF NOT EXISTS idx_messages_phone ON messages(phone, id);
  CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    product_id TEXT NOT NULL,
    amount REAL NOT NULL,
    method TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pendente',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
  CREATE TABLE IF NOT EXISTS outreach_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    sent_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
`);

// ---------- leads ----------

export function getLead(phone: string): Lead | undefined {
  return db.prepare("SELECT * FROM leads WHERE phone = ?").get(phone) as Lead | undefined;
}

export function upsertInboundLead(phone: string, name: string | null): Lead {
  db.prepare(
    `INSERT INTO leads (phone, name, source, status) VALUES (?, ?, 'inbound', 'conversando')
     ON CONFLICT(phone) DO UPDATE SET name = COALESCE(leads.name, excluded.name)`,
  ).run(phone, name);
  return getLead(phone)!;
}

export function insertProspect(p: {
  phone: string;
  business: string;
  category: string | null;
  address: string | null;
  rating: number | null;
  reviews: number | null;
  place_id: string;
}): boolean {
  const r = db
    .prepare(
      `INSERT OR IGNORE INTO leads (phone, business, category, address, rating, reviews, place_id, source, status)
       VALUES (?, ?, ?, ?, ?, ?, ?, 'google_maps', 'novo')`,
    )
    .run(p.phone, p.business, p.category, p.address, p.rating, p.reviews, p.place_id);
  return r.changes > 0;
}

export function setLeadStatus(phone: string, status: LeadStatus): void {
  db.prepare("UPDATE leads SET status = ? WHERE phone = ?").run(status, phone);
}

export function setBotPaused(phone: string, paused: boolean): void {
  db.prepare("UPDATE leads SET bot_paused = ? WHERE phone = ?").run(paused ? 1 : 0, phone);
}

export function touchLead(phone: string): void {
  db.prepare("UPDATE leads SET last_contact_at = datetime('now') WHERE phone = ?").run(phone);
}

export function mergeLeadNotes(phone: string, patch: Record<string, unknown>): Record<string, unknown> {
  const lead = getLead(phone);
  const current = lead?.notes ? (JSON.parse(lead.notes) as Record<string, unknown>) : {};
  const merged = { ...current, ...patch };
  db.prepare("UPDATE leads SET notes = ? WHERE phone = ?").run(JSON.stringify(merged), phone);
  return merged;
}

export function listLeads(status?: LeadStatus, limit = 50): Lead[] {
  return (
    status
      ? db.prepare("SELECT * FROM leads WHERE status = ? ORDER BY created_at DESC LIMIT ?").all(status, limit)
      : db.prepare("SELECT * FROM leads ORDER BY created_at DESC LIMIT ?").all(limit)
  ) as unknown as Lead[];
}

export function nextLeadToContact(): Lead | undefined {
  return db
    .prepare(
      `SELECT * FROM leads WHERE status = 'novo' AND source = 'google_maps'
       ORDER BY COALESCE(reviews, 0) DESC, created_at ASC LIMIT 1`,
    )
    .get() as Lead | undefined;
}

// ---------- histórico ----------

export function appendMessage(phone: string, msg: MessageParam): void {
  db.prepare("INSERT INTO messages (phone, role, content) VALUES (?, ?, ?)").run(
    phone,
    msg.role,
    JSON.stringify(msg.content),
  );
}

export function loadHistory(phone: string): MessageParam[] {
  const rows = db
    .prepare("SELECT role, content FROM messages WHERE phone = ? ORDER BY id ASC")
    .all(phone) as { role: string; content: string }[];
  return rows.map((r) => ({ role: r.role as MessageParam["role"], content: JSON.parse(r.content) }));
}

// ---------- pedidos ----------

export function createOrder(phone: string, productId: string, amount: number, method: Order["method"]): Order {
  const r = db
    .prepare("INSERT INTO orders (phone, product_id, amount, method) VALUES (?, ?, ?, ?)")
    .run(phone, productId, amount, method);
  return db.prepare("SELECT * FROM orders WHERE id = ?").get(r.lastInsertRowid) as unknown as Order;
}

export function latestOrder(phone: string): Order | undefined {
  return db
    .prepare("SELECT * FROM orders WHERE phone = ? AND status != 'cancelado' ORDER BY id DESC LIMIT 1")
    .get(phone) as Order | undefined;
}

export function setOrderStatus(id: number, status: Order["status"]): void {
  db.prepare("UPDATE orders SET status = ? WHERE id = ?").run(status, id);
}

// ---------- controle de disparos ----------

export function logOutreach(phone: string): void {
  db.prepare("INSERT INTO outreach_log (phone) VALUES (?)").run(phone);
}

export function outreachSentToday(): number {
  const row = db
    .prepare("SELECT COUNT(*) AS n FROM outreach_log WHERE date(sent_at, '-3 hours') = date('now', '-3 hours')")
    .get() as { n: number };
  return row.n;
}

export function lastOutreachAt(): Date | null {
  const row = db.prepare("SELECT MAX(sent_at) AS t FROM outreach_log").get() as { t: string | null };
  return row.t ? new Date(row.t.replace(" ", "T") + "Z") : null;
}
