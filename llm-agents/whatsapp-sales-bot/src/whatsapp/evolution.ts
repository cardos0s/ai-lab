/**
 * Cliente mínimo da Evolution API v2 (https://doc.evolution-api.com).
 * A Evolution conecta um número de WhatsApp via QR Code e expõe uma API REST
 * + webhooks. Não é a API oficial da Meta: use com moderação (ver README).
 */
import { config } from "../config.js";

async function call<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${config.EVOLUTION_URL.replace(/\/$/, "")}${path}/${config.EVOLUTION_INSTANCE}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", apikey: config.EVOLUTION_API_KEY },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`Evolution ${path} → HTTP ${res.status}: ${await res.text()}`);
  return (await res.json()) as T;
}

/** IDs das mensagens enviadas pela API — para distinguir de mensagens digitadas por você no celular. */
export const sentByBot = new Set<string>();

/** Envia texto. `typingMs` mostra "digitando..." antes de enviar (parece mais natural). */
export async function sendText(phone: string, text: string, typingMs = 0): Promise<void> {
  const r = await call<{ key?: { id?: string } }>("/message/sendText", { number: phone, text, delay: typingMs });
  if (r.key?.id) {
    sentByBot.add(r.key.id);
    if (sentByBot.size > 5000) sentByBot.delete(sentByBot.values().next().value!);
  }
}

/** Verifica quais números têm WhatsApp. Retorna o conjunto dos que existem. */
export async function whatsappExists(phones: string[]): Promise<Set<string>> {
  if (!phones.length) return new Set();
  const result = await call<{ exists: boolean; number: string; jid: string }[]>("/chat/whatsappNumbers", {
    numbers: phones,
  });
  return new Set(result.filter((r) => r.exists).map((r) => r.number));
}

// ---------------- webhook ----------------

export interface IncomingMessage {
  phone: string; // 55DDDNUMERO
  name: string | null;
  text: string;
  fromMe: boolean;
  id: string;
}

interface UpsertData {
  key?: { remoteJid?: string; remoteJidAlt?: string; senderPn?: string; fromMe?: boolean; id?: string };
  pushName?: string;
  messageType?: string;
  message?: {
    conversation?: string;
    extendedTextMessage?: { text?: string };
    imageMessage?: { caption?: string };
    documentMessage?: { fileName?: string; caption?: string };
    documentWithCaptionMessage?: { message?: { documentMessage?: { fileName?: string; caption?: string } } };
    audioMessage?: unknown;
    stickerMessage?: unknown;
    reactionMessage?: unknown;
  };
}

const jidToPhone = (jid: string) => jid.split("@")[0].split(":")[0];

/** Converte o payload do evento messages.upsert em uma mensagem de texto normalizada. */
export function parseWebhook(payload: unknown): IncomingMessage | null {
  const p = payload as { event?: string; data?: UpsertData | UpsertData[] };
  const event = (p.event ?? "").toLowerCase().replace("_", ".");
  if (event !== "messages.upsert") return null;

  const data = Array.isArray(p.data) ? p.data[0] : p.data;
  const key = data?.key;
  if (!key?.remoteJid || !data?.message) return null;
  if (key.remoteJid.endsWith("@g.us") || key.remoteJid === "status@broadcast") return null; // grupos/status

  // Contas novas do WhatsApp usam identificadores @lid; o telefone real vem em remoteJidAlt/senderPn.
  const jid = key.remoteJid.endsWith("@lid") ? (key.remoteJidAlt ?? key.senderPn ?? key.remoteJid) : key.remoteJid;

  const m = data.message;
  const doc = m.documentMessage ?? m.documentWithCaptionMessage?.message?.documentMessage;
  let text: string | undefined = m.conversation ?? m.extendedTextMessage?.text;
  if (text === undefined && m.imageMessage) {
    text = `[o cliente enviou uma IMAGEM${m.imageMessage.caption ? ` com a legenda: "${m.imageMessage.caption}"` : ""}]`;
  } else if (text === undefined && doc) {
    text = `[o cliente enviou um DOCUMENTO "${doc.fileName ?? "sem nome"}"${doc.caption ? ` com a legenda: "${doc.caption}"` : ""}]`;
  } else if (text === undefined && m.audioMessage) {
    text = "[o cliente enviou um ÁUDIO — você não consegue ouvir áudios; peça com gentileza para escrever]";
  }
  if (text === undefined || m.reactionMessage || m.stickerMessage) return null;

  return {
    phone: jidToPhone(jid),
    name: data.pushName ?? null,
    text,
    fromMe: Boolean(key.fromMe),
    id: key.id ?? "",
  };
}
