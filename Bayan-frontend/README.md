# Bayan Frontend - منصة بيان

AI-Powered Fake News Detection Platform

## Backend Integration

This frontend is integrated with the Bayan backend API running on `http://localhost:5000`.

### Available API Endpoints

The following backend endpoints are integrated:

- ✅ **GET /health** - API health check
- ✅ **GET /analytics** - Model performance metrics and statistics
- ✅ **POST /predict** - Predict credibility for a single article
- ✅ **POST /batch_predict** - Predict credibility for multiple articles

### Setup

1. **Install dependencies:**
   ```bash
   pnpm install
   ```

2. **Configure environment variables:**
   
   Copy `.env.example` to `.env.local`:
   ```bash
   cp .env.example .env.local
   ```
   
   Update the API URL if needed:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:5000
   ```
   
   For network access from other devices, use:
   ```env
   NEXT_PUBLIC_API_URL=http://10.60.234.177:5000
   ```

3. **Start the development server:**
   ```bash
   pnpm dev
   ```

4. **Make sure the backend API is running on port 5000**

### Pages

- **Home** (`/`) - Landing page with features, demo, and pricing
- **Check News** (`/check`) - Real-time news credibility checker using the `/predict` endpoint
- **Analytics** (`/analytics`) - Model performance dashboard using the `/analytics` endpoint

### API Client

The API client is located at `lib/api.ts` and provides typed methods for all endpoints:

```typescript
import { api } from '@/lib/api'

// Check health
const health = await api.health()

// Get analytics
const analytics = await api.analytics()

// Predict single article
const result = await api.predict("Article text here...")

// Batch predict multiple articles
const results = await api.batchPredict([
  "Article 1...",
  "Article 2...",
])
```

### Type Definitions

All API types are defined in `types/api.ts`:

- `PredictionResponse` - Single prediction result
- `BatchPredictionResponse` - Batch prediction results
- `AnalyticsResponse` - Model analytics and metrics
- `HealthResponse` - API health status

### Error Handling

The API client includes custom error handling through the `APIError` class:

```typescript
try {
  const result = await api.predict(text)
} catch (error) {
  if (error instanceof APIError) {
    console.error('API Error:', error.message, error.status)
  }
}
```

## Development

```bash
# Install dependencies
pnpm install

# Run development server
pnpm dev

# Build for production
pnpm build

# Start production server
pnpm start

# Lint code
pnpm lint
```

## Tech Stack

- **Framework:** Next.js 15 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **UI Components:** Radix UI
- **Icons:** Lucide React
- **API Client:** Fetch API with TypeScript

## License

© 2025 Bayan — منصة بيان. All rights reserved.
