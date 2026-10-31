# 🤖 WhatsApp Sales Bot: esteira automática de venda de sites

Um vendedor com IA que trabalha sozinho no WhatsApp. Ele **encontra** negócios sem site no Google Maps, **aborda**, **negocia**, **cobra** (Pix na sua chave ou link de cartão do seu banco) e **gera a landing page** do cliente a partir do briefing que coletou na conversa.

```
 Google Maps ──► filtra quem NÃO tem site ──► confere se tem WhatsApp ──► fila de leads
                                                                            │
                     (horário comercial, limite diário, intervalo aleatório)│
                                                                            ▼
 Cliente ◄──────────── WhatsApp (Evolution API) ◄──────────── Agente Claude + ferramentas
    │                                                          ├─ registrar_info (briefing)
    │  "quero no pix"                                          ├─ gerar_pix  → BR Code na SUA chave
    └──────────────────────────────────────────────────────►   ├─ enviar_link_cartao → link do seu banco
                                                               ├─ registrar_comprovante → te avisa
                                                               ├─ chamar_humano → pausa e te chama
                                                               └─ encerrar_contato (respeita o "não")
 Você confere o extrato ──► manda "/pago 55..." ──► bot dá boas-vindas ──► "/site 55..." gera o HTML
```

## O que já vem pronto

| Parte | Arquivo | Detalhes |
|---|---|---|
| Agente vendedor | `src/agent/` | Claude com ferramentas; histórico por contato no SQLite; junta mensagens picadas (debounce); responde em balões curtos com "digitando..." |
| Pix próprio | `src/payments/pix.ts` | Gera o **Pix copia e cola** (BR Code) com a sua chave e o valor. Testado contra o exemplo oficial do Banco Central. Sem gateway, sem taxa |
| Cartão parcelado | `CARD_PAYMENT_LINK` | Envia o link de pagamento do seu banco |
| Prospecção | `src/prospecting/` | Google Places API: busca, descarta quem tem site (Instagram/Linktree/`business.site` contam como "sem site") e checa se o número tem WhatsApp |
| Disparo seguro | `outreach.ts` | Começa **desligado**; seg-sex 9h-18h; até 15/dia; 6-15 min aleatórios entre envios; nunca aborda duas vezes |
| Opt-out | `server.ts` | "SAIR" bloqueia o contato na hora, sem passar pela IA |
| Atendimento humano | `server.ts` | Se você responder pelo celular do bot, ele sai da conversa sozinho |
| Gerador de site | `src/sites/generate.ts` | Landing page em um `index.html` (SEO local, botão de WhatsApp, regras da OAB para advogados) |
| Simulador | `npm run cli -- simular` | Converse com o bot no terminal antes de ligar o WhatsApp |

Preço e desconto **nunca** saem da IA: o servidor calcula a partir do `catalog.json` e bloqueia desconto acima de `MAX_DISCOUNT_PERCENT`. O código Pix e o link também são enviados pelo servidor, então o modelo não tem como errar um dígito.

## Passo a passo

### 1. Instalar

```bash
cd llm-agents/whatsapp-sales-bot
npm install
cp .env.example .env                    # preencha as chaves
cp catalog.example.json catalog.json    # seus produtos, preços e políticas
```

Requer Node 22.5+ (usa o SQLite nativo do Node).

### 2. Testar no terminal (só precisa da `ANTHROPIC_API_KEY`)

```bash
npm run cli -- simular              # você é um cliente que chamou o bot
npm run cli -- simular --prospect   # o bot aborda um escritório de advocacia fictício
```

Dentro do simulador, `/pago` simula você confirmando o pagamento. Ajuste o `catalog.json` e o prompt (`src/agent/prompt.ts`) até a conversa ficar do seu jeito.

### 3. Conectar o WhatsApp (Evolution API)

```bash
docker compose up -d   # Evolution + Postgres + Redis
npm start              # o bot, na porta 3000
```

1. Abra `http://localhost:8080/manager`, entre com a `EVOLUTION_API_KEY` e crie a instância `vendas` (mesmo nome de `EVOLUTION_INSTANCE`).
2. Leia o QR Code com o **chip do bot**. Use um número só para isso, não o seu pessoal.
3. O `docker-compose.yml` já aponta o webhook para `http://host.docker.internal:3000/webhook`. Em servidor, troque pela URL pública do bot.
4. Mande um "oi" de outro celular para o número do bot. A Renata responde.

### 4. Comandos (do seu WhatsApp `OWNER_PHONE` para o número do bot)

| Comando | O que faz |
|---|---|
| `/pago 5511...` | Confirma o pagamento (depois de você conferir o extrato). O bot dá boas-vindas e segue coletando o briefing |
| `/site 5511...` | Gera a landing page em `sites/<nome>/index.html` |
| `/pausar 5511...` / `/retomar 5511...` | Tira o bot da conversa e devolve |
| `/status` | Funil: abordados, negociando, aguardando pagamento, clientes |

O bot também te avisa sozinho quando gera um Pix, quando o cliente manda comprovante e quando pede um humano.

### 5. Prospectar

```bash
npm run cli -- prospectar "advogado trabalhista em Campinas"
npm run cli -- prospectar "clínica odontológica Moema São Paulo"
npm run cli -- leads novo           # confira a fila
```

Depois, `OUTREACH_ENABLED=true` no `.env` e reinicie. O servidor dispara no ritmo configurado.

## ⚠️ Leia antes de ligar a prospecção

Do jeito que está no post (abordar em massa quem não pediu), isso tem riscos reais. O código reduz esses riscos, mas não elimina:

- **Banimento do número.** Os termos do WhatsApp proíbem mensagem automatizada não solicitada, e a Evolution não é a API oficial. Denúncias de "spam" derrubam o chip. Por isso: número dedicado, volume baixo (comece com 5-10/dia), mensagem personalizada, opt-out em toda abordagem. Esquente o chip usando ele normalmente por alguns dias antes.
- **LGPD.** Telefone comercial público de empresa pode ser usado com base em *legítimo interesse*, desde que você ofereça saída fácil (o "SAIR" já faz isso), trate só o necessário e apague quando pedirem.
- **Termos do Google Maps.** A Places API restringe guardar o conteúdo retornado (nome, telefone etc.) por tempo indeterminado. Use os leads e descarte os antigos. Os campos de telefone e site caem num SKU mais caro do Text Search, então confira preço e cota gratuita no console do Google Cloud.
- **OAB.** Advogado só pode ter site sóbrio e informativo (Provimento 205/2021). O catálogo e o gerador já seguem isso, e é um bom argumento de venda.
- **Transparência.** O bot diz que é assistente virtual quando perguntam. Recomendo manter assim: esconder isso costuma dar errado quando o cliente descobre.

Alternativa de menor risco: deixe `OUTREACH_ENABLED=false` e coloque o número do bot em anúncios, Instagram ou Google. O bot vende igual para quem chega por conta própria.

## Custos aproximados

- **Claude**: algumas chamadas por mensagem do cliente. O prompt e as ferramentas ficam em cache, o que barateia o atendimento. Para economizar mais, use `ANTHROPIC_EFFORT=low`.
- **Google Places**: por busca, até 3 páginas de 20 resultados.
- **Pix**: R$ 0 (cai direto na sua conta). **Cartão**: a taxa do seu banco.

## Próximos passos

- **Publicação automática** do site gerado (API do Netlify, Vercel ou Cloudflare Pages) e envio do link ao cliente.
- **Pix com confirmação automática**: troque o Pix estático por cobrança via API do banco/PSP (webhook de pagamento), e o `/pago` deixa de ser manual.
- **Áudio**: transcrever áudios do cliente antes de mandar para o agente.
- **Follow-up**: recontato educado depois de X dias sem resposta (um só).

## Testes

```bash
npm test         # Pix (exemplo oficial BCB), parser do webhook, filtros, ferramentas e loop do agente com API falsa
npm run typecheck
```
