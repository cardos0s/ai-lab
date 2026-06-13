# 🤖 Kart AI Coach

Cérebro de IA do **[Copilot-kart](https://github.com/cardos0s/Copilot-kart)** — um app que analisa a telemetria de uma volta de kart e devolve coaching de pilotagem em linguagem natural.

> ⚠️ **Código extraído de um app em produção.** Estes arquivos vivem dentro do Copilot-kart (React Native / Expo) e dependem do contexto do app para rodar. Estão aqui como referência de arquitetura, não como pacote executável isolado.

## O que tem aqui

### `llm/` — Abstração multi-provider
Camada que esconde três APIs de LLM totalmente diferentes atrás de uma interface única. Cada piloto escolhe um provedor e cola a própria API key — **não há chave compartilhada nem fallback no servidor** (BYO key).

| Arquivo | Papel |
|---|---|
| `types.ts` | Interface `LLMClient`, tipos de mensagem e `LLMError` tipado por código |
| `index.ts` | Registry de providers + `getClient(provider)` + provider default |
| `claude.ts` | Cliente Anthropic (Claude) com prompt caching nativo |
| `gemini.ts` | Cliente Google (Gemini) — default recomendado |
| `openai.ts` | Cliente OpenAI |

### Pipeline de análise
| Arquivo | Papel |
|---|---|
| `lapDetector.ts` | Detecta início/fim de volta e setores a partir do stream de telemetria |
| `analysisPrompt.ts` | Engenharia de prompt — transforma telemetria crua no contexto que o LLM recebe |
| `analysis.ts` | Orquestra a chamada ao LLM e estrutura a resposta |
| `coachInsights.ts` | Deriva insights de coaching a partir da análise |
| `insights.ts` | Lógica de insights sobre os dados da volta |

## Conceitos demonstrados
- Arquitetura **provider-agnostic** para LLMs (troca de modelo sem mexer na lógica)
- **Engenharia de prompt** sobre dados numéricos (telemetria → contexto textual)
- Tratamento de erro tipado e resiliente (rede, rate limit, auth, etc.)
- Prompt caching nativo onde o provedor suporta
