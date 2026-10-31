import type Anthropic from "@anthropic-ai/sdk";
import { z } from "zod";
import { config } from "../config.js";
import { brl, findProduct } from "../catalog.js";
import {
  createOrder,
  getLead,
  latestOrder,
  mergeLeadNotes,
  setBotPaused,
  setLeadStatus,
  setOrderStatus,
} from "../db.js";
import { buildPixPayload } from "../payments/pix.js";

/** Contexto de execução de uma ferramenta durante um turno do agente. */
export interface ToolContext {
  phone: string;
  /** Mensagens que o sistema envia LITERALMENTE ao cliente (código Pix, link) — o modelo nunca as digita. */
  outbox: string[];
  notifyOwner: (text: string) => Promise<void>;
}

interface ToolDef<S extends z.ZodType> {
  name: string;
  description: string;
  schema: S;
  run: (input: z.infer<S>, ctx: ToolContext) => Promise<string>;
}

const define = <S extends z.ZodType>(t: ToolDef<S>) => t;

const desconto = z
  .number()
  .min(0)
  .max(100)
  .optional()
  .describe("Desconto em % aplicado sobre o preço do catálogo. Omita se não houver desconto.");

function priceWithDiscount(productId: string, discount = 0): { price: number; nome: string } | string {
  const p = findProduct(productId);
  if (!p) return `Produto "${productId}" não existe no catálogo.`;
  if (discount > config.MAX_DISCOUNT_PERCENT) {
    return `Desconto de ${discount}% não autorizado. O máximo é ${config.MAX_DISCOUNT_PERCENT}%.`;
  }
  return { price: Math.round(p.preco * (1 - discount / 100) * 100) / 100, nome: p.nome };
}

const label = (phone: string) => {
  const l = getLead(phone);
  return `${l?.business ?? l?.name ?? "Cliente"} (${phone})`;
};

export const TOOLS = [
  define({
    name: "registrar_info",
    description:
      "Salva o que você descobriu sobre o cliente (briefing do site, necessidades, objeções) e/ou atualiza a etapa da negociação. Chame sempre que aprender algo útil — os dados são usados para construir o site.",
    schema: z.object({
      etapa: z.enum(["conversando", "negociando"]).optional(),
      briefing: z
        .object({
          nome_negocio: z.string(),
          area_atuacao: z.string(),
          servicos: z.string(),
          diferenciais: z.string(),
          cidade_bairro: z.string(),
          whatsapp_contato: z.string(),
          cores_identidade: z.string(),
          produto_escolhido: z.string(),
          observacoes: z.string(),
        })
        .partial()
        .optional()
        .describe("Só os campos que você descobriu agora."),
    }),
    run: async (input, ctx) => {
      if (input.etapa) setLeadStatus(ctx.phone, input.etapa);
      if (input.briefing) mergeLeadNotes(ctx.phone, input.briefing);
      return "Registrado.";
    },
  }),

  define({
    name: "gerar_pix",
    description:
      "Gera o código Pix copia-e-cola com o valor do produto e envia automaticamente ao cliente numa mensagem separada, logo após sua resposta. Use quando o cliente escolher pagar via Pix.",
    schema: z.object({
      produto_id: z.string().describe("id do produto no catálogo"),
      desconto_percent: desconto,
    }),
    run: async ({ produto_id, desconto_percent }, ctx) => {
      if (!config.PIX_KEY || !config.PIX_MERCHANT_NAME || !config.PIX_CITY) {
        await ctx.notifyOwner(`⚠️ ${label(ctx.phone)} quer pagar no Pix, mas PIX_KEY/PIX_MERCHANT_NAME/PIX_CITY não estão configurados.`);
        throw new Error("Pix indisponível no momento. Avise que vai enviar em instantes e use chamar_humano.");
      }
      const r = priceWithDiscount(produto_id, desconto_percent);
      if (typeof r === "string") throw new Error(r);
      const order = createOrder(ctx.phone, produto_id, r.price, "pix");
      const code = buildPixPayload({
        key: config.PIX_KEY,
        merchantName: config.PIX_MERCHANT_NAME,
        merchantCity: config.PIX_CITY,
        amount: r.price,
        txid: `PED${order.id}`,
      });
      ctx.outbox.push(code);
      setLeadStatus(ctx.phone, "aguardando_pagamento");
      await ctx.notifyOwner(`🧾 Pix gerado: ${label(ctx.phone)} — ${r.nome} por ${brl(r.price)} (pedido #${order.id})`);
      return `Pedido #${order.id} criado: ${r.nome} por ${brl(r.price)}. O código Pix será enviado sozinho numa mensagem logo após a sua (não repita o código). Diga para copiar e colar no app do banco, informe o valor e peça para mandar o comprovante aqui.`;
    },
  }),

  define({
    name: "enviar_link_cartao",
    description:
      "Envia o link de pagamento parcelado no cartão (do banco) numa mensagem separada logo após sua resposta. Use quando o cliente quiser parcelar.",
    schema: z.object({
      produto_id: z.string(),
      desconto_percent: desconto,
    }),
    run: async ({ produto_id, desconto_percent }, ctx) => {
      if (!config.CARD_PAYMENT_LINK) {
        await ctx.notifyOwner(`💳 ${label(ctx.phone)} quer parcelar ${produto_id}, mas CARD_PAYMENT_LINK não está configurado.`);
        throw new Error("Link de cartão indisponível no momento. Avise que vai enviar em instantes e use chamar_humano.");
      }
      const r = priceWithDiscount(produto_id, desconto_percent);
      if (typeof r === "string") throw new Error(r);
      const order = createOrder(ctx.phone, produto_id, r.price, "cartao");
      ctx.outbox.push(config.CARD_PAYMENT_LINK);
      setLeadStatus(ctx.phone, "aguardando_pagamento");
      await ctx.notifyOwner(`💳 Link de cartão enviado: ${label(ctx.phone)} — ${r.nome} por ${brl(r.price)} (pedido #${order.id})`);
      return `Pedido #${order.id}: ${r.nome} por ${brl(r.price)}, parcelável em até ${config.CARD_MAX_INSTALLMENTS}x. O link será enviado logo após sua mensagem. Explique que no link ela informa o valor de ${brl(r.price)} e escolhe as parcelas, e peça o comprovante ao final.`;
    },
  }),

  define({
    name: "registrar_comprovante",
    description:
      "Use quando o cliente disser que pagou ou enviar um comprovante. Avisa o financeiro para conferir. Não confirma o pagamento.",
    schema: z.object({}),
    run: async (_input, ctx) => {
      const order = latestOrder(ctx.phone);
      if (order && order.status === "pendente") setOrderStatus(order.id, "em_analise");
      setLeadStatus(ctx.phone, "pagamento_em_analise");
      await ctx.notifyOwner(
        `💰 ${label(ctx.phone)} diz que pagou${order ? ` o pedido #${order.id} (${brl(order.amount)} via ${order.method})` : ""}.\nConfira no extrato e responda:\n/pago ${ctx.phone}`,
      );
      return "Financeiro avisado. Agradeça e diga que a confirmação sai assim que conferirem (normalmente em poucos minutos no horário comercial).";
    },
  }),

  define({
    name: "chamar_humano",
    description:
      "Transfere a conversa para uma pessoa da equipe e pausa você nesta conversa. Use quando o cliente pedir, para pedidos fora do catálogo, reclamações ou dúvidas que você não sabe responder.",
    schema: z.object({ motivo: z.string() }),
    run: async ({ motivo }, ctx) => {
      setBotPaused(ctx.phone, true);
      await ctx.notifyOwner(`🙋 ${label(ctx.phone)} precisa de atendimento humano.\nMotivo: ${motivo}\nPara devolver ao bot: /retomar ${ctx.phone}`);
      return "Transferido. Avise o cliente que uma pessoa da equipe continua o atendimento em instantes.";
    },
  }),

  define({
    name: "encerrar_contato",
    description:
      "Encerra a abordagem. 'sem_interesse' = a pessoa não quer agora; 'pediu_para_parar' = pediu para não receber mais mensagens (nunca mais será contatada).",
    schema: z.object({ motivo: z.enum(["sem_interesse", "pediu_para_parar"]) }),
    run: async ({ motivo }, ctx) => {
      setLeadStatus(ctx.phone, motivo === "pediu_para_parar" ? "optout" : "perdido");
      return "Encerrado. Despeça-se com educação em uma frase.";
    },
  }),
];

/** Definições no formato da API (JSON Schema gerado a partir do Zod). Ordem fixa = cache estável. */
export const TOOL_PARAMS: Anthropic.Beta.BetaTool[] = TOOLS.map((t) => {
  const { $schema: _ignored, ...schema } = z.toJSONSchema(t.schema) as Record<string, unknown>;
  return {
    name: t.name,
    description: t.description,
    input_schema: schema as Anthropic.Beta.BetaTool.InputSchema,
  };
});

export async function runTool(name: string, input: unknown, ctx: ToolContext): Promise<{ content: string; isError: boolean }> {
  const tool = TOOLS.find((t) => t.name === name);
  if (!tool) return { content: `Ferramenta desconhecida: ${name}`, isError: true };
  const parsed = tool.schema.safeParse(input);
  if (!parsed.success) return { content: `Entrada inválida: ${parsed.error.message}`, isError: true };
  try {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    return { content: await tool.run(parsed.data as any, ctx), isError: false };
  } catch (e) {
    return { content: (e as Error).message, isError: true };
  }
}
