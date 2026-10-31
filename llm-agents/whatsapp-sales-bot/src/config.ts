import { readFileSync, existsSync } from "node:fs";
import { z } from "zod";

// Carrega um .env simples (KEY=valor) sem dependência externa.
function loadDotEnv(path = ".env"): void {
  if (!existsSync(path)) return;
  for (const raw of readFileSync(path, "utf8").split("\n")) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq === -1) continue;
    const key = line.slice(0, eq).trim();
    let value = line.slice(eq + 1).trim();
    if (/^(["']).*\1$/.test(value)) value = value.slice(1, -1);
    if (process.env[key] === undefined) process.env[key] = value;
  }
}
loadDotEnv();

const bool = z
  .string()
  .optional()
  .transform((v) => v === "1" || v?.toLowerCase() === "true");

const Env = z.object({
  // --- IA ---
  ANTHROPIC_MODEL: z.string().default("claude-opus-5-5"),
  ANTHROPIC_EFFORT: z.enum(["low", "medium", "high", "xhigh", "max"]).default("medium"),

  // --- Persona / negócio ---
  BOT_NAME: z.string().default("Renata"),
  COMPANY_NAME: z.string().default("Minha Agência"),
  OWNER_PHONE: z.string().default(""), // seu WhatsApp pessoal (55DDD9XXXXXXXX): recebe alertas e manda comandos

  // --- WhatsApp (Evolution API) ---
  EVOLUTION_URL: z.string().default("http://localhost:8080"),
  EVOLUTION_API_KEY: z.string().default(""),
  EVOLUTION_INSTANCE: z.string().default("vendas"),
  WEBHOOK_SECRET: z.string().default(""), // opcional: exigido como ?secret= no webhook
  PORT: z.coerce.number().default(3000),

  // --- Pagamento ---
  PIX_KEY: z.string().default(""), // sua chave Pix (CPF/CNPJ, e-mail, telefone +55..., ou aleatória)
  PIX_MERCHANT_NAME: z.string().default(""), // nome do recebedor (até 25 caracteres)
  PIX_CITY: z.string().default(""), // cidade do recebedor (até 15 caracteres)
  CARD_PAYMENT_LINK: z.string().default(""), // link de pagamento parcelado do seu banco
  CARD_MAX_INSTALLMENTS: z.coerce.number().default(12),
  MAX_DISCOUNT_PERCENT: z.coerce.number().min(0).max(50).default(10),

  // --- Prospecção ---
  GOOGLE_PLACES_API_KEY: z.string().default(""),
  OUTREACH_ENABLED: bool,
  OUTREACH_DAILY_LIMIT: z.coerce.number().default(15),
  OUTREACH_MIN_INTERVAL_MIN: z.coerce.number().default(6),
  OUTREACH_MAX_INTERVAL_MIN: z.coerce.number().default(15),
  OUTREACH_HOURS: z.string().default("9-18"), // janela no fuso de São Paulo, seg-sex

  // --- Infra ---
  DB_PATH: z.string().default("data/bot.db"),
  CATALOG_PATH: z.string().default("catalog.json"),
  SITES_DIR: z.string().default("sites"),
  REPLY_DEBOUNCE_MS: z.coerce.number().default(8000), // espera o cliente terminar de digitar
});

export const config = Env.parse(process.env);
export type Config = typeof config;

export function requireConfig<K extends keyof Config>(...keys: K[]): void {
  const missing = keys.filter((k) => !config[k]);
  if (missing.length) {
    throw new Error(`Configure no .env: ${missing.join(", ")}`);
  }
}
