"use client"

import { useEffect, useState } from "react"
import { Activity, BarChart3, Database, TrendingUp } from "lucide-react"
import { GlassCard } from "@/components/ui/glass-card"
import { api } from "@/lib/api"
import type { AnalyticsResponse } from "@/types/api"
import { Skeleton } from "@/components/ui/skeleton"

export function AnalyticsDashboard() {
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const data = await api.analytics()
        setAnalytics(data)
      } catch (err) {
        setError("Failed to load analytics")
        console.error("Analytics error:", err)
      } finally {
        setLoading(false)
      }
    }

    fetchAnalytics()
  }, [])

  if (loading) {
    return (
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <GlassCard key={i} className="p-6">
            <Skeleton className="h-20 w-full bg-white/10" />
          </GlassCard>
        ))}
      </div>
    )
  }

  if (error || !analytics) {
    return (
      <GlassCard className="p-6 border-red-500/50 bg-red-500/10">
        <p className="text-red-400 text-sm">{error || "Failed to load analytics"}</p>
      </GlassCard>
    )
  }

  const { model_info, performance_metrics, dataset_stats, predictions_count } = analytics

  return (
    <div className="space-y-6">
      {/* Model Info */}
      <GlassCard className="p-6">
        <div className="flex items-start justify-between">
          <div>
            <h3 className="text-lg font-semibold mb-2">Model Information</h3>
            <div className="space-y-1 text-sm text-muted-foreground">
              <p>
                <span className="font-medium">Type:</span> {model_info.model_type}
              </p>
              <p>
                <span className="font-medium">Version:</span> {model_info.version}
              </p>
              <p>
                <span className="font-medium">Last Updated:</span>{" "}
                {new Date(model_info.last_updated).toLocaleDateString()}
              </p>
            </div>
          </div>
          <Activity className="h-8 w-8 text-primary" />
        </div>
      </GlassCard>

      {/* Performance Metrics */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Accuracy</span>
              <BarChart3 className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{(performance_metrics.accuracy * 100).toFixed(1)}%</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Precision</span>
              <BarChart3 className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{(performance_metrics.precision * 100).toFixed(1)}%</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Recall</span>
              <BarChart3 className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{(performance_metrics.recall * 100).toFixed(1)}%</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">F1 Score</span>
              <BarChart3 className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{(performance_metrics.f1_score * 100).toFixed(1)}%</p>
          </div>
        </GlassCard>
      </div>

      {/* Dataset Stats */}
      <div className="grid gap-4 md:grid-cols-3">
        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Total Samples</span>
              <Database className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{dataset_stats.total_samples.toLocaleString()}</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Fake Samples</span>
              <Database className="h-4 w-4 text-red-500" />
            </div>
            <p className="text-3xl font-bold">{dataset_stats.fake_samples.toLocaleString()}</p>
            <p className="text-xs text-muted-foreground mt-1">
              {((dataset_stats.fake_samples / dataset_stats.total_samples) * 100).toFixed(1)}% of total
            </p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Real Samples</span>
              <Database className="h-4 w-4 text-green-500" />
            </div>
            <p className="text-3xl font-bold">{dataset_stats.real_samples.toLocaleString()}</p>
            <p className="text-xs text-muted-foreground mt-1">
              {((dataset_stats.real_samples / dataset_stats.total_samples) * 100).toFixed(1)}% of total
            </p>
          </div>
        </GlassCard>
      </div>

      {/* Predictions Count */}
      <div className="grid gap-4 md:grid-cols-3">
        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Total Predictions</span>
              <TrendingUp className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{predictions_count.total.toLocaleString()}</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">Today</span>
              <TrendingUp className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{predictions_count.today.toLocaleString()}</p>
          </div>
        </GlassCard>

        <GlassCard className="p-6">
          <div className="flex flex-col">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-muted-foreground">This Week</span>
              <TrendingUp className="h-4 w-4 text-primary" />
            </div>
            <p className="text-3xl font-bold">{predictions_count.this_week.toLocaleString()}</p>
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
