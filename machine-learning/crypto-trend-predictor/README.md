# 🧮 Crypto Trend Predictor

Web API em **.NET + ML.NET** que prevê a tendência de uma criptomoeda (**alta**, **baixa** ou **estável**) a partir de dados recentes de mercado.

## Como funciona
Um classificador **multiclasse** treinado com o trainer `SdcaMaximumEntropy` do ML.NET, usando como features os preços de abertura, máxima, mínima, fechamento e volume.

```
Open · High · Low · Close · Volume  ──►  modelo ML.NET  ──►  Up / Down / Stable
```

O pipeline (em [`Services/CryptoPredictionService.cs`](./Services/CryptoPredictionService.cs)):
1. Carrega o CSV de treino (`Data/crypto-trends.csv`) num `IDataView`
2. Mapeia o label e concatena as features
3. Treina com `SdcaMaximumEntropy` (classificação multiclasse)
4. Expõe uma `PredictionEngine` para previsões individuais

## Estrutura
```
├── Controllers/CryptoController.cs      # endpoint da API
├── Services/CryptoPredictionService.cs  # treino + inferência (ML.NET)
├── Models/                              # CryptoData (input) · CryptoPrediction (output)
└── Data/crypto-trends.csv               # dataset de treino
```

## Rodando
```bash
dotnet run
```
A API sobe e expõe o endpoint de previsão (ver `CryptoTrendPredictor.http` para exemplos de request).

## Conceitos demonstrados
- Classificação multiclasse com **ML.NET**
- Pipeline de transformação de dados (feature engineering)
- Servir um modelo de ML atrás de uma **Web API** em ASP.NET Core
