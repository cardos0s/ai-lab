using Microsoft.ML;
using CryptoTrendPredictor.Models;

namespace CryptoTrendPredictor.Services;

public class CryptoPredictionService
{
    private readonly MLContext _mlContext;
    private PredictionEngine<CryptoData, CryptoPrediction> _predictionEngine;

    public CryptoPredictionService()
    {
        _mlContext = new MLContext(); // Contexto do ML.NET
        TrainModel("Data/crypto-trends.csv"); // Treina com seu CSV
    }

    private void TrainModel(string dataPath)
    {
        // 1. Carrega os dados do CSV para um IDataView
        var dataView = _mlContext.Data.LoadFromTextFile<CryptoData>(
            dataPath, 
            hasHeader: true, 
            separatorChar: ',');

        // 2. Define o pipeline: mapeia Label, concatena as features, treina e converte a previsão
        var pipeline = _mlContext.Transforms.Conversion.MapValueToKey("Label")
            .Append(_mlContext.Transforms.Concatenate("Features", "Open", "High", "Low", "Close", "Volume"))
            .Append(_mlContext.MulticlassClassification.Trainers.SdcaMaximumEntropy())
            .Append(_mlContext.Transforms.Conversion.MapKeyToValue("PredictedLabel"));

        // 3. Treina o modelo
        var model = pipeline.Fit(dataView);

        // 4. Cria engine para fazer previsões com base em uma instância
        _predictionEngine = _mlContext.Model.CreatePredictionEngine<CryptoData, CryptoPrediction>(model);
    }

    public string PredictTrend(CryptoData input)
    {
        var prediction = _predictionEngine.Predict(input);
        return prediction.Prediction;
    }
}