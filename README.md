<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:8A2BE2,100:00D4FF&height=160&section=header&text=AI%20Lab&fontSize=48&fontColor=FFFFFF&fontAlignY=35&desc=Intelig%C3%AAncia%20Artificial%20%C2%B7%20Machine%20Learning%20%C2%B7%20Vis%C3%A3o%20Computacional&descSize=16&descAlignY=58&descColor=FFFFFF"/>

<p align="center">
  Laboratório central de Inteligência Artificial — implementações, experimentos e estudos reunidos por domínio.<br/>
  De algoritmos clássicos a agentes com LLM em produção.
</p>

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,cs,dotnet,ts,tensorflow&perline=9" />
</p>

---

## 🎓 Novo em IA? Comece pela trilha para iniciantes

Uma série de capítulos que explicam IA **do zero, em linguagem simples e com analogias** — de "o que é IA?" até entender o que faz o ChatGPT funcionar. Sem fórmula assustadora.

👉 **[Trilha completa: IA para iniciantes](./iniciantes)**

| [1 · O que é IA](./iniciantes/01-o-que-e-ia.md) | [2 · Como aprende](./iniciantes/02-como-a-maquina-aprende.md) | [3 · Redes Neurais](./iniciantes/03-redes-neurais.md) | [4 · Convolucionais](./iniciantes/04-redes-convolucionais.md) | [5 · Recorrentes](./iniciantes/05-redes-recorrentes.md) | [6 · LLMs](./iniciantes/06-transformers-e-llms.md) |
|---|---|---|---|---|---|

---

## 🗺️ Mapa do laboratório

| Domínio | Projeto | Stack | O que demonstra |
|---|---|---|---|
| 🤖 **LLM Agents** | [Kart AI Coach](./llm-agents/kart-ai-coach) | TypeScript | Abstração multi-provider (Claude · Gemini · OpenAI), engenharia de prompt e análise de telemetria |
| 🧮 **Machine Learning** | [Crypto Trend Predictor](./machine-learning/crypto-trend-predictor) | C# · ML.NET | Classificação multiclasse (alta/baixa/estável) treinada sobre dados de mercado |
| 🧬 **Algoritmos Genéticos** | [Knapsack / Mochila](./genetic-algorithms/knapsack) | Python | AG com seleção por roleta, crossover e mutação para o Problema da Mochila |
| 👁️ **Visão Computacional** | [Eye Controlled Mouse](./computer-vision/eye-controlled-mouse) | Python · OpenCV · MediaPipe | Controle do cursor por rastreamento ocular em tempo real |
| 🧠 **Redes Neurais** | [Perceptron](./neural-networks/perceptron) | C# · Markdown | Fundamentos do perceptron — artigo técnico e didático |
| 🎲 **Simulação** | [World Cup 2026](./simulation/worldcup-2026) | Python · NumPy | Previsão da Copa por modelo Elo + Monte Carlo (48 seleções) |
| 🖨️ **Impressão 3D** | [Brinco bovino com QR](./3d-printing/cattle-ear-tag) | Python · trimesh · shapely | Gerador paramétrico de brinco de vaca em 2 cores (STL) com rebaixo para etiqueta de QR impressa (PDF) |

---

## 🚀 IA em produção

Parte da minha IA vive **dentro de produtos reais**, costurada na arquitetura do app. Aqui ficam as referências:

- **[Copilot-kart](https://github.com/cardos0s/Copilot-kart)** — Coach de pilotagem com LLM + visão/telemetria para kart. O cérebro de IA dele está extraído em [`llm-agents/kart-ai-coach`](./llm-agents/kart-ai-coach).
- **Aurora** *(privado)* — Assistente visual para pessoas cegas e com baixa visão, usando visão computacional.
- **fluent-mirror-ai** *(privado)* — Aquisição de idiomas por voz com clonagem de voz.

---

## 📂 Como navegar

Cada pasta de domínio tem seu próprio `README` com contexto, como rodar e os conceitos envolvidos. Os projetos são independentes — não há um build único do repositório.

```
ai-lab/
├── iniciantes/          # 🎓 Trilha de IA do zero (RN, CNN, RNN, LLM)
├── llm-agents/          # Agentes e integrações com LLM
├── machine-learning/    # Modelos supervisionados (ML.NET)
├── genetic-algorithms/  # Otimização e meta-heurísticas
├── computer-vision/     # OpenCV / MediaPipe
├── neural-networks/     # Fundamentos de redes neurais
├── simulation/          # Monte Carlo / modelos probabilísticos
└── 3d-printing/         # Geração paramétrica de peças para impressão 3D
```

---

<p align="center">
  <b>Feito por <a href="https://github.com/cardos0s">Julia Cardoso</a></b> · Fundadora da Cortex Tech
</p>
