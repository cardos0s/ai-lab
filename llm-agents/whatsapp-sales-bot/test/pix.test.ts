import { test } from "node:test";
import assert from "node:assert/strict";
import { buildPixPayload, crc16 } from "../src/payments/pix.js";

test("CRC16 bate com o exemplo do manual do BR Code (BCB)", () => {
  const exemplo =
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-4266554400005204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***6304";
  assert.equal(crc16(exemplo), "1D3D");
});

test("gera o mesmo payload do exemplo do BCB", () => {
  const payload = buildPixPayload({
    key: "123e4567-e12b-12d1-a456-426655440000",
    merchantName: "Fulano de Tal",
    merchantCity: "BRASILIA",
  });
  assert.equal(
    payload,
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-4266554400005204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D",
  );
});

test("inclui valor, txid e remove acentos", () => {
  const payload = buildPixPayload({
    key: "+55 (11) 99999-0000",
    merchantName: "João Ninguém",
    merchantCity: "São Paulo",
    amount: 997,
    txid: "PED-42",
  });
  assert.match(payload, /0114\+5511999990000/);
  assert.match(payload, /5406997\.00/);
  assert.match(payload, /5912Joao Ninguem/);
  assert.match(payload, /6009Sao Paulo/);
  assert.match(payload, /0505PED42/);
  // CRC final é válido para o próprio payload
  assert.equal(payload.slice(-4), crc16(payload.slice(0, -4)));
});
