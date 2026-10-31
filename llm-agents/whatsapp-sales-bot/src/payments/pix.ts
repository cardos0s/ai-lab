/**
 * Gera o "Pix copia e cola" (BR Code estático) com a SUA chave Pix.
 * O dinheiro cai direto na sua conta — sem gateway e sem taxa.
 *
 * Formato EMV/BR Code conforme o Manual de Padrões para Iniciação do Pix (BCB):
 * cada campo é ID (2 dígitos) + tamanho (2 dígitos) + valor, e o payload termina
 * com o CRC16-CCITT (poly 0x1021, init 0xFFFF) do próprio payload.
 *
 * Limitação: Pix estático não avisa quando foi pago. A confirmação é feita por você
 * (comando /pago no WhatsApp) depois de conferir o extrato. Se um dia quiser
 * confirmação automática, troque por um Pix dinâmico via API do seu banco/PSP.
 */

export interface PixInput {
  key: string; // chave Pix: CPF/CNPJ (só dígitos), e-mail, +55DDDNUMERO ou chave aleatória
  merchantName: string; // até 25 caracteres
  merchantCity: string; // até 15 caracteres
  amount?: number; // em reais; omita para o pagador digitar o valor
  txid?: string; // identificador do pedido (até 25, só letras e números)
  description?: string;
}

const field = (id: string, value: string): string => {
  if (value.length > 99) throw new Error(`Campo ${id} do Pix excede 99 caracteres`);
  return id + String(value.length).padStart(2, "0") + value;
};

// Remove acentos e caracteres fora do conjunto aceito pelos apps de banco.
const sanitize = (s: string, max: number): string =>
  s
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^A-Za-z0-9 .\-@]/g, "")
    .trim()
    .slice(0, max);

export function crc16(payload: string): string {
  let crc = 0xffff;
  for (let i = 0; i < payload.length; i++) {
    crc ^= payload.charCodeAt(i) << 8;
    for (let b = 0; b < 8; b++) {
      crc = crc & 0x8000 ? ((crc << 1) ^ 0x1021) & 0xffff : (crc << 1) & 0xffff;
    }
  }
  return crc.toString(16).toUpperCase().padStart(4, "0");
}

export function normalizePixKey(key: string): string {
  const k = key.trim();
  if (k.includes("@")) return k.toLowerCase(); // e-mail
  if (/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(k)) return k.toLowerCase(); // aleatória
  if (k.startsWith("+")) return "+" + k.replace(/\D/g, ""); // telefone
  return k.replace(/\D/g, ""); // CPF/CNPJ
}

export function buildPixPayload(input: PixInput): string {
  const account =
    field("00", "br.gov.bcb.pix") +
    field("01", normalizePixKey(input.key)) +
    (input.description ? field("02", sanitize(input.description, 40)) : "");

  const txid = (input.txid ?? "").replace(/[^A-Za-z0-9]/g, "").slice(0, 25) || "***";

  let payload =
    field("00", "01") +
    field("26", account) +
    field("52", "0000") +
    field("53", "986") +
    (input.amount !== undefined ? field("54", input.amount.toFixed(2)) : "") +
    field("58", "BR") +
    field("59", sanitize(input.merchantName, 25)) +
    field("60", sanitize(input.merchantCity, 15)) +
    field("62", field("05", txid));

  payload += "6304";
  return payload + crc16(payload);
}
