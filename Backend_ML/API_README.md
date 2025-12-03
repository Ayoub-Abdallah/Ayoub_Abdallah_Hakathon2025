# Arabic Fake News Detection API

Flask API for detecting fake news in Arabic text using an ensemble of classical ML models.

## Features

- **Single Article Prediction**: Classify individual news articles
- **Batch Prediction**: Process multiple articles at once
- **Analytics Dashboard**: View model performance and prediction statistics
- **86.31% Accuracy**: High-performance ensemble model

## Installation

```bash
# Install dependencies
pip install flask flask-cors
```

## Usage

### Start the API

```bash
python api.py
```

The API will start on `http://localhost:5000`

### Endpoints

#### 1. Health Check
```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "model": "Weighted Voting Ensemble",
  "accuracy": "86.31%",
  "timestamp": "2025-12-02T22:30:00"
}
```

#### 2. Predict Single Article
```bash
POST /predict
Content-Type: application/json

{
  "text": "Arabic news article text here",
  "title": "Optional article title"
}
```

Response:
```json
{
  "prediction": "credible",
  "confidence": 0.8951,
  "label": "Credible (Real)",
  "probabilities": {
    "not_credible": 0.1049,
    "credible": 0.8951
  },
  "text_length": 450,
  "cleaned_length": 420,
  "timestamp": "2025-12-02T22:30:00"
}
```

#### 3. Batch Prediction
```bash
POST /batch_predict
Content-Type: application/json

{
  "articles": [
    {"text": "First article", "title": "Title 1"},
    {"text": "Second article"}
  ]
}
```

Response:
```json
{
  "total": 2,
  "processed": 2,
  "results": [
    {
      "index": 0,
      "prediction": "credible",
      "confidence": 0.8951,
      "label": "Credible (Real)",
      "probabilities": {
        "not_credible": 0.1049,
        "credible": 0.8951
      }
    },
    {
      "index": 1,
      "prediction": "not_credible",
      "confidence": 0.8202,
      "label": "Not Credible (Fake)",
      "probabilities": {
        "not_credible": 0.8202,
        "credible": 0.1798
      }
    }
  ],
  "timestamp": "2025-12-02T22:30:00"
}
```

#### 4. Analytics
```bash
GET /analytics
```

Response:
```json
{
  "model_performance": {
    "test_accuracy": 0.8631,
    "test_f1_score": 0.8635,
    "best_model": "Weighted_Voting",
    "confusion_matrix": {
      "true_fake_predicted_fake": 12433,
      "true_fake_predicted_real": 2132,
      "true_real_predicted_fake": 2726,
      "true_real_predicted_real": 18188
    },
    "class_metrics": {
      "fake_news": {
        "precision": 0.8202,
        "recall": 0.8536,
        "f1_score": 0.8366,
        "support": 14565
      },
      "real_news": {
        "precision": 0.8951,
        "recall": 0.8697,
        "f1_score": 0.8822,
        "support": 20914
      }
    }
  },
  "predictions_stats": {
    "total_predictions": 150,
    "fake_news_count": 45,
    "real_news_count": 105,
    "fake_percentage": 30.0,
    "real_percentage": 70.0,
    "average_confidence": 0.8456
  },
  "feature_info": {
    "total_features": 8000,
    "feature_type": "TF-IDF",
    "ngram_range": "(1, 3)",
    "preprocessing": [
      "Arabic diacritics removal",
      "Alef normalization",
      "Tatweel removal",
      "URL/mention cleaning"
    ]
  },
  "dataset_info": {
    "total_articles": 236522,
    "credible_articles": 139427,
    "not_credible_articles": 97095,
    "sources": 84
  }
}
```

## Testing with cURL

### Test prediction:
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "text": "هذا نص تجريبي لمقال إخباري باللغة العربية",
    "title": "عنوان المقال"
  }'
```

### Test analytics:
```bash
curl http://localhost:5000/analytics
```

### Test health:
```bash
curl http://localhost:5000/health
```

## Model Details

- **Model Type**: Weighted Voting Ensemble
- **Components**: Random Forest, Logistic Regression, Calibrated Linear SVM
- **Accuracy**: 86.31%
- **F1-Score**: 86.35%
- **Features**: 8,000 TF-IDF features (1-3 word n-grams)
- **Dataset**: 236,522 Arabic news articles from AFND

## Performance Metrics

| Metric | Fake News | Real News |
|--------|-----------|-----------|
| Precision | 82.02% | 89.51% |
| Recall | 85.36% | 86.97% |
| F1-Score | 83.66% | 88.22% |

## License

MIT
