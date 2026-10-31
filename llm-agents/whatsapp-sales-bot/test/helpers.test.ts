import { test } from "node:test";
import assert from "node:assert/strict";
process.env.DB_PATH = ":memory:";
process.env.PIX_KEY = "12345678909";
process.env.PIX_MERCHANT_NAME = "Teste";
process.env.PIX_CITY = "Sao Paulo";
process.env.MAX_DISCOUNT_PERCENT = "10";

const { parseWebhook } = await import("../src/whatsapp/evolution.js");
const { hasRealWebsite, normalizeBrPhone, isMobile } = await import("../src/prospecting/places.js");
const { runTool, TOOL_PARAMS } = await import("../src/agent/tools.js");
const { upsertInboundLead, latestOrder, getLead } = await import("../src/db.js");

test("parseWebhook extrai texto, ignora grupos e resolve @lid", () => {
  const base = { event: "messages.upsert", data: { key: { remoteJid: "5511999990000@s.whatsapp.net", fromMe: false, id: "A1" }, pushName: "Ana", message: { conversation: "Oi" } } };
  assert.deepEqual(parseWebhook(base), { phone: "5511999990000", name: "Ana", text: "Oi", fromMe: false, id: "A1" });
  assert.equal(parseWebhook({ ...base, data: { ...base.data, key: { remoteJid: "123@g.us" } } }), null);
  const lid = { event: "MESSAGES_UPSERT", data: { key: { remoteJid: "999@lid", remoteJidAlt: "5511888887777@s.whatsapp.net", id: "B" }, message: { extendedTextMessage: { text: "Olá" } } } };
  assert.equal(parseWebhook(lid)?.phone, "5511888887777");
  const img = { event: "messages.upsert", data: { key: { remoteJid: "5511999990000@s.whatsapp.net", id: "C" }, message: { imageMessage: { caption: "comprovante" } } } };
  assert.match(parseWebhook(img)!.text, /IMAGEM.*comprovante/);
});

test("filtro de site e telefone", () => {
  assert.equal(hasRealWebsite(undefined), false);
  assert.equal(hasRealWebsite("https://www.instagram.com/escritorio"), false);
  assert.equal(hasRealWebsite("https://fulano.business.site"), false);
  assert.equal(hasRealWebsite("https://silvaadvocacia.com.br"), true);
  assert.equal(normalizeBrPhone("+55 11 99876-5432"), "5511998765432");
  assert.equal(normalizeBrPhone("+1 415 555 0000"), null);
  assert.equal(isMobile("5511998765432"), true);
  assert.equal(isMobile("551132345678"), false);
});

test("tools: schemas válidos, desconto limitado e Pix sai pela outbox", async () => {
  assert.ok(TOOL_PARAMS.every((t) => t.input_schema.type === "object"));
  upsertInboundLead("5511000000001", "Teste");
  const ctx = { phone: "5511000000001", outbox: [] as string[], notifyOwner: async () => {} };

  const tooMuch = await runTool("gerar_pix", { produto_id: "landing", desconto_percent: 30 }, ctx);
  assert.equal(tooMuch.isError, true);
  assert.equal(ctx.outbox.length, 0);

  const ok = await runTool("gerar_pix", { produto_id: "landing", desconto_percent: 10 }, ctx);
  assert.equal(ok.isError, false);
  assert.equal(ctx.outbox.length, 1);
  assert.match(ctx.outbox[0], /^000201.*5406897\.30.*6304[0-9A-F]{4}$/);
  assert.equal(latestOrder("5511000000001")?.amount, 897.3);
  assert.equal(getLead("5511000000001")?.status, "aguardando_pagamento");

  const bad = await runTool("gerar_pix", { produto_id: "inexistente" }, ctx);
  assert.equal(bad.isError, true);
});
