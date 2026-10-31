import { createInterface } from "node:readline/promises";
import { config } from "./config.js";
import { db, getLead, insertProspect, listLeads, type LeadStatus } from "./db.js";
import { enqueueIncoming, idle, sendOpening, type Messenger } from "./agent/agent.js";
import { prospect } from "./prospecting/outreach.js";
import { generateSite } from "./sites/generate.js";

const [cmd, ...args] = process.argv.slice(2);

const terminal: Messenger = {
  send: async (_phone, text) => console.log(`\n\x1b[32m${config.BOT_NAME}:\x1b[0m ${text}`),
  notifyOwner: async (text) => console.log(`\n\x1b[33m[aviso p/ você]\x1b[0m ${text}`),
};

async function simulate(asProspect: boolean): Promise<void> {
  const phone = "5500000000000";
  db.prepare("DELETE FROM messages WHERE phone = ?").run(phone);
  db.prepare("DELETE FROM orders WHERE phone = ?").run(phone);
  db.prepare("DELETE FROM leads WHERE phone = ?").run(phone);

  if (asProspect) {
    insertProspect({
      phone,
      business: "Silva & Moraes Advocacia",
      category: "Advogado",
      address: "R. Augusta, 1500 - Consolação, São Paulo - SP",
      rating: 4.8,
      reviews: 37,
      place_id: "simulado",
    });
    await sendOpening(phone, terminal);
  }

  console.log(`\n(Simulador — você é o cliente. Digite /sair para terminar, /pago para simular a confirmação do pagamento.)`);
  const rl = createInterface({ input: process.stdin, output: process.stdout });
  while (true) {
    const line = (await rl.question("\n\x1b[36mVocê:\x1b[0m ")).trim();
    if (!line) continue;
    if (line === "/sair") break;
    if (line === "/pago") {
      enqueueIncoming(phone, null, "Pagamento CONFIRMADO pelo financeiro. Agradeça, dê boas-vindas como cliente e continue coletando o briefing que faltar.", terminal, { internal: true, debounceMs: 0 });
    } else {
      enqueueIncoming(phone, "Cliente Teste", line, terminal, { debounceMs: 0 });
    }
    await idle();
  }
  rl.close();
  const lead = getLead(phone);
  console.log(`\nStatus final: ${lead?.status} · briefing: ${lead?.notes ?? "(vazio)"}`);
}

async function main(): Promise<void> {
  switch (cmd) {
    case "server": {
      const { startServer } = await import("./server.js");
      startServer();
      return;
    }
    case "simular":
      await simulate(args.includes("--prospect"));
      return;
    case "prospectar": {
      const query = args.filter((a) => !a.startsWith("--")).join(" ");
      if (!query) throw new Error('Uso: npm run cli -- prospectar "advogado trabalhista em Campinas"');
      const r = await prospect(query, { checkWhatsapp: !args.includes("--sem-checar-whatsapp") });
      console.log(`🔎 ${r.found} encontrados · ${r.withoutSite} sem site · ${r.saved} novos leads salvos`);
      return;
    }
    case "leads": {
      for (const l of listLeads(args[0] as LeadStatus | undefined, 100)) {
        console.log(`${l.status.padEnd(22)} ${l.phone}  ${l.business ?? l.name ?? ""}${l.bot_paused ? "  [bot pausado]" : ""}`);
      }
      return;
    }
    case "gerar-site": {
      if (!args[0]) throw new Error("Uso: npm run cli -- gerar-site 5511999999999");
      console.log(`✅ ${await generateSite(args[0])}`);
      return;
    }
    default:
      console.log(`Comandos:
  server                         sobe o webhook do WhatsApp + disparos agendados
  simular [--prospect]           conversa com o bot no terminal (sem WhatsApp)
  prospectar "<busca>"           busca no Google Maps negócios sem site e salva como leads
  leads [status]                 lista os leads
  gerar-site <telefone>          gera a landing page a partir do briefing coletado`);
  }
}

main().catch((e) => {
  console.error(`❌ ${(e as Error).message}`);
  process.exit(1);
});
