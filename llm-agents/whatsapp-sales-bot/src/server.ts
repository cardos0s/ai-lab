import { createServer, type IncomingMessage as Req } from "node:http";
import { config } from "./config.js";
import { brl, findProduct } from "./catalog.js";
import {
  appendMessage,
  getLead,
  latestOrder,
  listLeads,
  outreachSentToday,
  setBotPaused,
  setLeadStatus,
  setOrderStatus,
} from "./db.js";
import { enqueueIncoming, type Messenger } from "./agent/agent.js";
import { outreachTick } from "./prospecting/outreach.js";
import { generateSite } from "./sites/generate.js";
import { parseWebhook, sendText, sentByBot } from "./whatsapp/evolution.js";

const typing = (text: string) => Math.min(6000, 1200 + text.length * 35);

const whatsapp: Messenger = {
  send: (phone, text) => sendText(phone, text, typing(text)),
  notifyOwner: async (text) => {
    console.log(`[dono] ${text}`);
    if (config.OWNER_PHONE) await sendText(config.OWNER_PHONE, text).catch((e) => console.error(e));
  },
};

// ---------------- comandos do dono ----------------
// Mande do SEU WhatsApp (OWNER_PHONE) para o número do bot.

async function ownerCommand(text: string): Promise<string> {
  const [cmd, arg] = text.trim().split(/\s+/, 2);
  const phone = arg?.replace(/\D/g, "");
  const lead = phone ? getLead(phone) : undefined;

  switch (cmd.toLowerCase()) {
    case "/pago": {
      if (!lead) return "Uso: /pago 5511999999999";
      const order = latestOrder(lead.phone);
      if (order) setOrderStatus(order.id, "pago");
      setLeadStatus(lead.phone, "cliente");
      setBotPaused(lead.phone, false);
      const produto = order ? findProduct(order.product_id) : undefined;
      enqueueIncoming(
        lead.phone,
        null,
        `Pagamento CONFIRMADO pelo financeiro${order ? ` (pedido #${order.id}, ${brl(order.amount)})` : ""}. Agradeça, dê boas-vindas como cliente, informe o prazo${produto?.prazo_dias ? ` de ${produto.prazo_dias} dias úteis` : ""} e continue coletando o briefing que faltar.`,
        whatsapp,
        { internal: true, debounceMs: 500 },
      );
      return `✅ ${lead.business ?? lead.phone} marcado como cliente. Quando o briefing estiver completo: /site ${lead.phone}`;
    }
    case "/pausar":
      if (!lead) return "Uso: /pausar 5511999999999";
      setBotPaused(lead.phone, true);
      return `⏸️ Bot pausado para ${lead.phone}. Responda você mesmo pelo WhatsApp do bot.`;
    case "/retomar":
      if (!lead) return "Uso: /retomar 5511999999999";
      setBotPaused(lead.phone, false);
      return `▶️ Bot reativado para ${lead.phone}.`;
    case "/site": {
      if (!lead) return "Uso: /site 5511999999999";
      generateSite(lead.phone)
        .then((file) => whatsapp.notifyOwner(`🌐 Site de ${lead.business ?? lead.phone} gerado em ${file}. Revise os <!-- REVISAR --> e publique.`))
        .catch((e) => whatsapp.notifyOwner(`❌ Falha ao gerar site: ${(e as Error).message}`));
      return "⏳ Gerando o site, aviso quando terminar (leva alguns minutos).";
    }
    case "/status": {
      const count = (s: Parameters<typeof listLeads>[0]) => listLeads(s, 10_000).length;
      return [
        `📊 Abordagens hoje: ${outreachSentToday()}/${config.OUTREACH_DAILY_LIMIT}`,
        `Novos na fila: ${count("novo")}`,
        `Conversando: ${count("conversando") + count("abordado")}`,
        `Negociando: ${count("negociando")}`,
        `Aguardando pagamento: ${count("aguardando_pagamento")}`,
        `Pagamento em análise: ${count("pagamento_em_analise")}`,
        `Clientes: ${count("cliente")}`,
      ].join("\n");
    }
    default:
      return "Comandos: /pago <tel> · /pausar <tel> · /retomar <tel> · /site <tel> · /status";
  }
}

// ---------------- webhook ----------------

async function readBody(req: Req): Promise<unknown> {
  const chunks: Buffer[] = [];
  for await (const c of req) chunks.push(c as Buffer);
  return JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}");
}

async function handleWebhook(payload: unknown): Promise<void> {
  const msg = parseWebhook(payload);
  if (!msg) return;

  if (msg.fromMe) {
    // Mensagem saiu do número do bot. Se não foi a API que mandou, foi você digitando
    // no celular: o bot sai da conversa para não atropelar o atendimento humano.
    setTimeout(() => {
      if (sentByBot.has(msg.id) || !getLead(msg.phone)) return;
      setBotPaused(msg.phone, true);
      appendMessage(msg.phone, { role: "user", content: `⟦SISTEMA⟧ Um atendente humano enviou ao cliente: "${msg.text}"` });
      console.log(`[humano] você respondeu ${msg.phone} manualmente — bot pausado (/retomar ${msg.phone} para reativar)`);
    }, 3000);
    return;
  }

  if (config.OWNER_PHONE && msg.phone === config.OWNER_PHONE && msg.text.startsWith("/")) {
    await sendText(config.OWNER_PHONE, await ownerCommand(msg.text));
    return;
  }

  // Opt-out explícito: tratado sem IA, na hora.
  if (/^\s*(sair|parar|pare|stop|descadastrar|remover)\s*[.!]*\s*$/i.test(msg.text)) {
    if (getLead(msg.phone)) setLeadStatus(msg.phone, "optout");
    await sendText(msg.phone, "Pronto, não vou mais te enviar mensagens. Desculpe o incômodo e sucesso! 🙏");
    return;
  }

  enqueueIncoming(msg.phone, msg.name, msg.text, whatsapp);
}

export function startServer(): void {
  const server = createServer(async (req, res) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    if (req.method === "GET" && url.pathname === "/health") {
      res.writeHead(200).end("ok");
      return;
    }
    if (req.method === "POST" && url.pathname.startsWith("/webhook")) {
      if (config.WEBHOOK_SECRET && url.searchParams.get("secret") !== config.WEBHOOK_SECRET) {
        res.writeHead(401).end();
        return;
      }
      try {
        const body = await readBody(req);
        res.writeHead(200).end("ok"); // responde rápido; processa em seguida
        await handleWebhook(body);
      } catch (e) {
        if (!res.headersSent) res.writeHead(400).end();
        console.error("[webhook] erro:", e);
      }
      return;
    }
    res.writeHead(404).end();
  });

  server.listen(config.PORT, () => {
    console.log(`🤖 ${config.BOT_NAME} ouvindo em http://localhost:${config.PORT}/webhook`);
    console.log(
      config.OUTREACH_ENABLED
        ? `📣 Prospecção ativa: até ${config.OUTREACH_DAILY_LIMIT}/dia, ${config.OUTREACH_HOURS}h seg-sex`
        : "📣 Prospecção ativa DESLIGADA (OUTREACH_ENABLED=true para ligar). Respondendo só quem chamar.",
    );
  });

  setInterval(() => void outreachTick(whatsapp).catch((e) => console.error("[abordagem]", e)), 60_000);
}
