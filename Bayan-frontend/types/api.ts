// API Response Types

export interface PredictionResponse {
  prediction: number
  label: string
  confidence: number
  text?: string
}

export interface BatchPredictionResponse {
  predictions: PredictionResponse[]
  total_processed: number
}

export interface AnalyticsResponse {
  model_info: {
    model_type: string
    version: string
    last_updated: string
  }
  performance_metrics: {
    accuracy: number
    precision: number
    recall: number
    f1_score: number
  }
  dataset_stats: {
    total_samples: number
    fake_samples: number
    real_samples: number
  }
  predictions_count: {
    total: number
    today: number
    this_week: number
  }
}

export interface HealthResponse {
  status: string
  timestamp: string
}

// API Request Types
export interface PredictRequest {
  text: string
}

export interface BatchPredictRequest {
  texts: string[]
}
