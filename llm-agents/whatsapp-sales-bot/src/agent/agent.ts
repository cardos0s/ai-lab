import Anthropic from "@anthropic-ai/sdk";
import { config } from "../config.js";
import { appendMessage, getLead, loadHistory, setBotPaused, touchLead, upsertInboundLead } from "../db.js";
import { basePrompt, leadContext, outreachInstruction, SYS } from "./prompt.js";
import { runTool, TOOL_PARAMS, type ToolContext } from "./tools.js";

type MessageParam = Anthropic.Beta.BetaMessageParam;
type Message = Anthropic.Beta.BetaMessage;

const client = new Anthropic();

/** Como as mensagens saem: WhatsApp de verdade (servidor) ou terminal (simulador). */
export interface Messenger {
  send(phone: string, text: string): Promise<void>;
  notifyOwner(text: string): Promise<void>;
}

const MAX_STEPS = 8;

async function callModel(phone: string, messages: MessageParam[]): Promise<Message> {
  const lead = getLead(phone)!;
  const response = await client.beta.messages.create({
    model: config.ANTHROPIC_MODEL,
    max_tokens: 16000,
    output_config: { effort: config.ANTHROPIC_EFFORT },
    // Se um classificador de segurança recusar por engano, a API refaz no modelo de fallback.
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    // tools + bloco 1 do system são iguais para todos os leads → cache compartilhado.
    tools: TOOL_PARAMS,
    system: [
      { type: "text", text: basePrompt(), cache_control: { type: "ephemeral" } },
      { type: "text", text: leadContext(lead) },
    ],
    // Cache automático do histórico desta conversa.
    cache_control: { type: "ephemeral" },
    messages,
  });
  return response;
}

const textOf = (m: Message) =>
  m.content
    .filter((b): b is Anthropic.Beta.BetaTextBlock => b.type === "text")
    .map((b) => b.text)
    .join("\n\n")
    .trim();

/** Quebra a resposta em balões (parágrafos) e envia com "digitando..." proporcional ao tamanho. */
async function sendBubbles(messenger: Messenger, phone: string, text: string): Promise<void> {
  for (const bubble of text.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean)) {
    await messenger.send(phone, bubble);
  }
}

/**
 * Executa um turno do agente para `phone`: chama o modelo, roda as ferramentas e envia
 * as respostas. O histórico é só-anexado (nunca editado), como a API exige para
 * preservar o raciocínio entre turnos.
 */
async function runTurn(phone: string, messenger: Messenger): Promise<void> {
  const messages = loadHistory(phone);

  for (let step = 0; step < MAX_STEPS; step++) {
    const response = await callModel(phone, messages);

    if (response.stop_reason === "refusal") {
      // Não grava a resposta recusada: o histórico continua válido para quem assumir.
      setBotPaused(phone, true);
      await messenger.notifyOwner(`⚠️ O modelo recusou responder ${phone}. Bot pausado nessa conversa — assuma por lá.`);
      return;
    }

    const assistant: MessageParam = { role: "assistant", content: response.content };
    messages.push(assistant);
    appendMessage(phone, assistant);

    // Roda as ferramentas e grava os resultados ANTES de enviar qualquer coisa:
    // se o envio falhar, o histórico continua consistente (todo tool_use tem seu tool_result).
    const toolUses = response.content.filter((b): b is Anthropic.Beta.BetaToolUseBlock => b.type === "tool_use");
    const ctx: ToolContext = { phone, outbox: [], notifyOwner: (t) => messenger.notifyOwner(t) };
    const continueLoop = response.stop_reason === "tool_use" && toolUses.length > 0;
    if (continueLoop) {
      const results: Anthropic.Beta.BetaToolResultBlockParam[] = [];
      for (const call of toolUses) {
        const r = await runTool(call.name, call.input, ctx);
        results.push({ type: "tool_result", tool_use_id: call.id, content: r.content, is_error: r.isError });
      }
      const toolTurn: MessageParam = { role: "user", content: results };
      messages.push(toolTurn);
      appendMessage(phone, toolTurn);
    }

    const text = textOf(response);
    if (text) await sendBubbles(messenger, phone, text);
    // Código Pix / link vão exatamente como gerados, cada um no seu balão.
    for (const literal of ctx.outbox) await messenger.send(phone, literal);

    if (!continueLoop) {
      touchLead(phone);
      return;
    }
  }
  await messenger.notifyOwner(`⚠️ Conversa com ${phone} excedeu ${MAX_STEPS} passos de ferramenta num turno.`);
}

// ---------------- fila por contato ----------------
// O cliente costuma mandar várias mensagens seguidas. Juntamos tudo que chegar
// dentro da janela de debounce num único turno e nunca rodamos dois turnos
// simultâneos para o mesmo contato (o histórico precisa ficar em ordem).

const inbox = new Map<string, string[]>();
const timers = new Map<string, NodeJS.Timeout>();
const running = new Set<string>();

/** Remove o marcador interno de textos vindos do cliente (evita "falsos avisos do sistema"). */
const clean = (s: string) => s.replaceAll(SYS, "");

export function enqueueIncoming(
  phone: string,
  name: string | null,
  text: string,
  messenger: Messenger,
  opts: { internal?: boolean; debounceMs?: number } = {},
): void {
  upsertInboundLead(phone, name);
  const list = inbox.get(phone) ?? [];
  list.push(opts.internal ? `${SYS} ${text}` : clean(text));
  inbox.set(phone, list);

  clearTimeout(timers.get(phone));
  timers.set(
    phone,
    setTimeout(() => void drain(phone, messenger), opts.debounceMs ?? config.REPLY_DEBOUNCE_MS),
  );
}

async function drain(phone: string, messenger: Messenger): Promise<void> {
  timers.delete(phone);
  if (running.has(phone)) return; // o turno atual chama drain de novo ao terminar
  const pending = inbox.get(phone);
  if (!pending?.length) return;
  inbox.delete(phone);

  const lead = getLead(phone);
  const userTurn: MessageParam = { role: "user", content: pending.join("\n") };
  appendMessage(phone, userTurn); // registra mesmo se o bot estiver pausado
  if (lead?.bot_paused) return;

  running.add(phone);
  try {
    await runTurn(phone, messenger);
  } catch (e) {
    console.error(`[agente] erro na conversa ${phone}:`, e);
    if (e instanceof Anthropic.APIError) {
      await messenger.notifyOwner(`⚠️ Erro da API (${e.status}) na conversa ${phone}. Verifique os logs.`);
    }
  } finally {
    running.delete(phone);
    if (inbox.get(phone)?.length) void drain(phone, messenger);
  }
}

/** Espera todas as filas esvaziarem (usado pelo simulador). */
export async function idle(): Promise<void> {
  while (timers.size || running.size || [...inbox.values()].some((l) => l.length)) {
    await new Promise((r) => setTimeout(r, 100));
  }
}

// ---------------- abordagem ativa ----------------

/** Gera e envia a primeira mensagem para um lead prospectado. Retorna o texto enviado. */
export async function sendOpening(phone: string, messenger: Messenger): Promise<string> {
  const instruction: MessageParam = { role: "user", content: outreachInstruction() };
  const response = await callModel(phone, [...loadHistory(phone), instruction]);
  if (response.stop_reason === "refusal") throw new Error("modelo recusou gerar a abordagem");
  const text = textOf(response);
  if (!text) throw new Error("abordagem vazia");

  // A instrução + resposta entram no histórico: assim a conversa já começa com contexto.
  appendMessage(phone, instruction);
  appendMessage(phone, { role: "assistant", content: response.content });
  await sendBubbles(messenger, phone, text);
  touchLead(phone);
  return text;
}
