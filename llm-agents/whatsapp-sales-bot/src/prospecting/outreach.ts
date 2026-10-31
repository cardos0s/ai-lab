import { config } from "../config.js";
import {
  insertProspect,
  lastOutreachAt,
  logOutreach,
  nextLeadToContact,
  outreachSentToday,
  setLeadStatus,
} from "../db.js";
import { sendOpening, type Messenger } from "../agent/agent.js";
import { hasRealWebsite, isMobile, searchPlaces } from "./places.js";
import { whatsappExists } from "../whatsapp/evolution.js";

/** Busca no Google Maps, filtra quem não tem site e tem WhatsApp, e salva como leads "novo". */
export async function prospect(query: string, opts: { checkWhatsapp: boolean }): Promise<{
  found: number;
  withoutSite: number;
  saved: number;
}> {
  const all = await searchPlaces(query);
  let candidates = all.filter((p) => !hasRealWebsite(p.website));

  if (opts.checkWhatsapp) {
    const exists = await whatsappExists(candidates.map((c) => c.phone));
    candidates = candidates.filter((c) => exists.has(c.phone));
  } else {
    // Sem como checar, fica só com celulares (fixo raramente tem WhatsApp).
    candidates = candidates.filter((c) => isMobile(c.phone));
  }

  let saved = 0;
  for (const c of candidates) if (insertProspect(c)) saved++;
  return { found: all.length, withoutSite: all.filter((p) => !hasRealWebsite(p.website)).length, saved };
}

// ---------------- disparo controlado ----------------

const SP_TZ = "America/Sao_Paulo";

function inBusinessHours(now = new Date()): boolean {
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: SP_TZ, weekday: "short", hour: "numeric", hour12: false })
    .formatToParts(now)
    .reduce<Record<string, string>>((acc, p) => ({ ...acc, [p.type]: p.value }), {});
  const [start, end] = config.OUTREACH_HOURS.split("-").map(Number);
  const hour = Number(parts.hour) % 24;
  return !["Sat", "Sun"].includes(parts.weekday) && hour >= start && hour < end;
}

let nextGapMs = 0;
const randomGap = () =>
  (config.OUTREACH_MIN_INTERVAL_MIN + Math.random() * (config.OUTREACH_MAX_INTERVAL_MIN - config.OUTREACH_MIN_INTERVAL_MIN)) * 60_000;

/**
 * Chamado a cada minuto pelo servidor. Envia no máximo UMA abordagem por vez,
 * respeitando horário comercial, limite diário e intervalo aleatório entre envios.
 * Volume baixo e espaçado é o que mais reduz o risco de o número ser banido.
 */
export async function outreachTick(messenger: Messenger): Promise<void> {
  if (!config.OUTREACH_ENABLED || !inBusinessHours()) return;
  if (outreachSentToday() >= config.OUTREACH_DAILY_LIMIT) return;

  const last = lastOutreachAt();
  if (!nextGapMs) nextGapMs = randomGap();
  if (last && Date.now() - last.getTime() < nextGapMs) return;

  const lead = nextLeadToContact();
  if (!lead) return;

  // Marca antes de enviar para nunca abordar duas vezes, mesmo se algo falhar no meio.
  setLeadStatus(lead.phone, "abordado");
  logOutreach(lead.phone);
  nextGapMs = randomGap();
  try {
    const text = await sendOpening(lead.phone, messenger);
    console.log(`[abordagem] ${lead.business} (${lead.phone}): ${text.replace(/\n/g, " ")}`);
  } catch (e) {
    console.error(`[abordagem] falhou para ${lead.phone}:`, e);
  }
}
