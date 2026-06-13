using Microsoft.ML.Data;

namespace CryptoTrendPredictor.Models;

public class CryptoPrediction
{
    [ColumnName("PredictedLabel")]
    public string Prediction { get; set; } = string.Empty;
} 