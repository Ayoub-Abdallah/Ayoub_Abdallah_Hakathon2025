import Link from "next/link"
import { ArrowLeft } from "lucide-react"
import { GradientBackground } from "@/components/ui/gradient-background"
import { AudioWaveIcon } from "@/components/ui/audio-wave-icon"
import { AnalyticsDashboard } from "@/components/analytics-dashboard"

export default function AnalyticsPage() {
  return (
    <div className="flex min-h-screen flex-col">
      <GradientBackground />

      {/* Header */}
      <header className="sticky top-0 z-40 w-full backdrop-blur-md bg-white/5 border-b border-white/10">
        <div className="container flex h-16 items-center justify-between">
          <Link href="/" className="flex items-center space-x-2 hover:opacity-80 transition-opacity">
            <ArrowLeft className="h-5 w-5" />
            <span className="text-sm font-medium">Back</span>
          </Link>
          <Link href="/" className="flex items-center space-x-2">
            <AudioWaveIcon className="h-6 w-6 text-primary" />
            <span className="font-bold">Bayan</span>
          </Link>
          <div className="w-20" /> {/* Spacer for centering */}
        </div>
      </header>

      <main className="flex-1">
        <section className="container py-12 md:py-20">
          <div className="space-y-8">
            {/* Title Section */}
            <div className="text-center space-y-4">
              <h1 className="font-heading text-4xl md:text-5xl gradient-text">Model Analytics</h1>
              <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
                Real-time performance metrics and statistics for our fake news detection model
              </p>
            </div>

            {/* Analytics Dashboard */}
            <AnalyticsDashboard />
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/10 py-6 backdrop-blur-md bg-white/5">
        <div className="container text-center">
          <p className="text-sm text-muted-foreground">© 2025 Bayan. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}
