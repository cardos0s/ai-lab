import { readFileSync, existsSync } from "node:fs";
import { z } from "zod";
import { config } from "./config.js";

const Produto = z.object({
  id: z.string(),
  nome: z.string(),
  preco: z.number().positive(),
  prazo_dias: z.number().optional(),
  inclui: z.array(z.string()).default([]),
  ideal_para: z.string().optional(),
  recorrente: z.boolean().optional(),
});

const Catalog = z.object({
  produtos: z.array(Produto).min(1),
  extras: z.array(Produto).default([]),
  politicas: z.record(z.string(), z.unknown()).default({}),
});

export type Produto = z.infer<typeof Produto>;
export type Catalog = z.infer<typeof Catalog>;

let cached: Catalog | null = null;

export function loadCatalog(): Catalog {
  if (cached) return cached;
  const path = existsSync(config.CATALOG_PATH) ? config.CATALOG_PATH : "catalog.example.json";
  cached = Catalog.parse(JSON.parse(readFileSync(path, "utf8")));
  return cached;
}

export function findProduct(id: string): Produto | undefined {
  const c = loadCatalog();
  return [...c.produtos, ...c.extras].find((p) => p.id === id);
}

export const brl = (v: number) =>
  v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
