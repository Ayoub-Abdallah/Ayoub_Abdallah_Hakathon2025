"use client"

import { useState } from "react"
import Link from "next/link"
import { ArrowLeft, CheckCircle, AlertTriangle, XCircle } from "lucide-react"
import { Button } from "@/components/ui/button"
import { GradientBackground } from "@/components/ui/gradient-background"
import { GlassCard } from "@/components/ui/glass-card"
import { AudioWaveIcon } from "@/components/ui/audio-wave-icon"
import { api, APIError } from "@/lib/api"
import type { PredictionResponse } from "@/types/api"

interface AnalysisResult {
  prediction: number
  label: string
  confidence: number
  credibilityScore: number
  reliability: string
}

export default function CheckPage() {
  const [text, setText] = useState("")
  const [language, setLanguage] = useState<"en" | "ar">("en")
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyze = async () => {
    if (!text.trim()) return

    setIsAnalyzing(true)
    setError(null)
    setResult(null)

    try {
      const response = await api.predict(text)
      
      // Convert prediction to credibility score (0 = fake, 1 = real)
      // If prediction is 1 (real), credibility is high
      // If prediction is 0 (fake), credibility is low
      const credibilityScore = response.prediction === 1 
        ? Math.round(response.confidence * 100) 
        : Math.round((1 - response.confidence) * 100)

      const analysisResult: AnalysisResult = {
        prediction: response.prediction,
        label: response.label,
        confidence: response.confidence,
        credibilityScore,
        reliability: credibilityScore > 70 ? "High" : credibilityScore > 40 ? "Medium" : "Low",
      }

      setResult(analysisResult)
    } catch (err) {
      if (err instanceof APIError) {
        setError(err.message)
      } else {
        setError("Failed to analyze text. Please try again.")
      }
      console.error("Analysis error:", err)
    } finally {
      setIsAnalyzing(false)
    }
  }

  const isArabic = language === "ar"

  return (
    <div className={`flex min-h-screen flex-col ${isArabic ? "rtl" : "ltr"}`} dir={isArabic ? "rtl" : "ltr"}>
      <GradientBackground />

      {/* Header */}
      <header className="sticky top-0 z-40 w-full backdrop-blur-md bg-white/5 border-b border-white/10">
        <div className="container flex h-16 items-center justify-between">
          <Link href="/" className="flex items-center space-x-2 hover:opacity-80 transition-opacity">
            <ArrowLeft className="h-5 w-5" />
            <span className="text-sm font-medium">{isArabic ? "العودة" : "Back"}</span>
          </Link>
          <Link href="/" className="flex items-center space-x-2">
            <AudioWaveIcon className="h-6 w-6 text-primary" />
            <span className="font-bold">Bayan</span>
          </Link>
          <Button
            variant="outline"
            size="sm"
            className="glass-button bg-transparent"
            onClick={() => setLanguage(isArabic ? "en" : "ar")}
          >
            {isArabic ? "English" : "العربية"}
          </Button>
        </div>
      </header>

      <main className="flex-1">
        <section className="container max-w-3xl py-12 md:py-20">
          <div className="space-y-8">
            {/* Title Section */}
            <div className="text-center space-y-4">
              <h1 className="font-heading text-4xl md:text-5xl gradient-text text-balance">
                {isArabic ? "التحقق من مصداقية الخبر" : "Check News Credibility"}
              </h1>
              <p className="text-lg text-muted-foreground max-w-2xl mx-auto text-balance">
                {isArabic
                  ? "الصق النص أو الخبر وسنقوم بتحليله باستخدام الذكاء الاصطناعي للكشف عن المعلومات المضللة"
                  : "Paste your news or text below and our AI will analyze it to detect potential misinformation"}
              </p>
            </div>

            {/* Input Card */}
            <GlassCard className="p-6 md:p-8">
              <div className="space-y-4">
                <label className="block">
                  <span className="text-sm font-medium mb-2 block">
                    {isArabic ? "ألصق النص المراد التحقق من صحته..." : "Paste the news or text you want to verify…"}
                  </span>
                  <textarea
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    placeholder={isArabic ? "ألصق المحتوى هنا..." : "Paste content here..."}
                    className="w-full min-h-40 p-4 rounded-lg bg-white/10 border border-white/20 text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 resize-none"
                  />
                </label>
                <Button
                  onClick={handleAnalyze}
                  disabled={!text.trim() || isAnalyzing}
                  size="lg"
                  className="w-full bg-primary/90 backdrop-blur-sm"
                >
                  {isAnalyzing
                    ? isArabic
                      ? "جارٍ التحليل..."
                      : "Analyzing..."
                    : isArabic
                      ? "التحقق من الخبر"
                      : "Check Credibility"}
                </Button>
              </div>
            </GlassCard>

            {/* Error Message */}
            {error && (
              <GlassCard className="p-6 md:p-8 border-red-500/50 bg-red-500/10 animate-in fade-in">
                <div className="flex items-start gap-3">
                  <XCircle className="h-6 w-6 text-red-500 flex-shrink-0 mt-0.5" />
                  <div className="flex-1">
                    <h3 className="font-semibold text-red-400 mb-1">
                      {isArabic ? "خطأ في التحليل" : "Analysis Error"}
                    </h3>
                    <p className="text-sm text-red-300">{error}</p>
                  </div>
                </div>
              </GlassCard>
            )}

            {/* Results Section */}
            {result && (
              <div className="space-y-4 animate-in fade-in">
                {/* Score Card */}
                <GlassCard className="p-6 md:p-8">
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h2 className="text-2xl font-bold">{isArabic ? "النتيجة الأولية" : "Analysis Result"}</h2>
                      {result.prediction === 1 ? (
                        <CheckCircle className="h-8 w-8 text-green-500" />
                      ) : result.credibilityScore > 40 ? (
                        <AlertTriangle className="h-8 w-8 text-yellow-500" />
                      ) : (
                        <XCircle className="h-8 w-8 text-red-500" />
                      )}
                    </div>

                    {/* Prediction Label */}
                    <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{isArabic ? "التصنيف" : "Classification"}</span>
                        <span
                          className={`px-3 py-1 rounded-full text-sm font-semibold ${
                            result.prediction === 1
                              ? "bg-green-500/20 text-green-300"
                              : "bg-red-500/20 text-red-300"
                          }`}
                        >
                          {result.label.toUpperCase()}
                        </span>
                      </div>
                    </div>

                    {/* Confidence Score */}
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-muted-foreground">
                          {isArabic ? "نسبة الثقة" : "Model Confidence"}
                        </span>
                        <span className="text-2xl font-bold">{Math.round(result.confidence * 100)}%</span>
                      </div>
                      <div className="w-full h-3 bg-white/10 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-primary transition-all"
                          style={{ width: `${result.confidence * 100}%` }}
                        />
                      </div>
                    </div>

                    {/* Credibility Score */}
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-muted-foreground">
                          {isArabic ? "درجة المصداقية" : "Credibility Score"}
                        </span>
                        <span className="text-2xl font-bold">{result.credibilityScore}%</span>
                      </div>
                      <div className="w-full h-3 bg-white/10 rounded-full overflow-hidden">
                        <div
                          className={`h-full transition-all ${
                            result.credibilityScore > 60
                              ? "bg-green-500"
                              : result.credibilityScore > 40
                                ? "bg-yellow-500"
                                : "bg-red-500"
                          }`}
                          style={{ width: `${result.credibilityScore}%` }}
                        />
                      </div>
                    </div>

                    {/* Reliability Status */}
                    <div className="flex items-center justify-between p-4 rounded-lg bg-white/5 border border-white/10">
                      <span className="font-medium">{isArabic ? "حالة الموثوقية" : "Reliability Status"}</span>
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-semibold ${
                          result.credibilityScore > 60
                            ? "bg-green-500/20 text-green-300"
                            : result.credibilityScore > 40
                              ? "bg-yellow-500/20 text-yellow-300"
                              : "bg-red-500/20 text-red-300"
                        }`}
                      >
                        {isArabic
                          ? result.reliability === "High"
                            ? "موثوق"
                            : result.reliability === "Medium"
                              ? "متوسط"
                              : "غير موثوق"
                          : result.reliability}
                      </span>
                    </div>
                  </div>
                </GlassCard>

                {/* Interpretation */}
                <GlassCard className="p-6 md:p-8">
                  <h3 className="text-xl font-bold mb-4">{isArabic ? "تفسير النتيجة" : "Interpretation"}</h3>
                  <div className="space-y-3 text-sm leading-relaxed">
                    <p className="text-muted-foreground">
                      {result.prediction === 1 ? (
                        isArabic ? (
                          <>
                            تم تصنيف هذا المحتوى على أنه <span className="text-green-400 font-semibold">حقيقي</span> بنسبة ثقة{" "}
                            {Math.round(result.confidence * 100)}%. يبدو أن المحتوى موثوق ولا يحتوي على علامات واضحة للمعلومات المضللة.
                          </>
                        ) : (
                          <>
                            This content has been classified as{" "}
                            <span className="text-green-400 font-semibold">REAL</span> with{" "}
                            {Math.round(result.confidence * 100)}% confidence. The content appears to be credible and
                            shows no obvious signs of misinformation.
                          </>
                        )
                      ) : (
                        isArabic ? (
                          <>
                            تم تصنيف هذا المحتوى على أنه <span className="text-red-400 font-semibold">مزيف</span> بنسبة ثقة{" "}
                            {Math.round(result.confidence * 100)}%. قد يحتوي المحتوى على معلومات مضللة أو غير دقيقة. يُنصح بالتحقق من مصادر إضافية.
                          </>
                        ) : (
                          <>
                            This content has been classified as{" "}
                            <span className="text-red-400 font-semibold">FAKE</span> with{" "}
                            {Math.round(result.confidence * 100)}% confidence. The content may contain misinformation or
                            inaccuracies. We recommend verifying with additional sources.
                          </>
                        )
                      )}
                    </p>
                    <p className="text-muted-foreground text-xs">
                      {isArabic
                        ? "تنويه: هذا التحليل مبني على نموذج الذكاء الاصطناعي وقد لا يكون دقيقًا بنسبة 100٪. يُنصح دائمًا بالتحقق من مصادر متعددة."
                        : "Disclaimer: This analysis is based on an AI model and may not be 100% accurate. Always verify with multiple sources."}
                    </p>
                  </div>
                </GlassCard>

                {/* Action Buttons */}
                <div className="flex flex-col sm:flex-row gap-3">
                  <Button
                    variant="outline"
                    className="flex-1 glass-button bg-transparent"
                    onClick={() => {
                      setText("")
                      setResult(null)
                      setError(null)
                    }}
                  >
                    {isArabic ? "فحص آخر" : "Check Another"}
                  </Button>
                  <Button className="flex-1 bg-primary/90 backdrop-blur-sm" asChild>
                    <Link href="/">{isArabic ? "العودة للرئيسية" : "Back to Home"}</Link>
                  </Button>
                </div>
              </div>
            )}

            {/* Empty State Message */}
            {!result && !isAnalyzing && text && (
              <div className="text-center text-muted-foreground">
                {isArabic ? "اضغط زر التحقق من الخبر أعلاه" : "Click the Check Credibility button above to analyze"}
              </div>
            )}
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/10 py-6 backdrop-blur-md bg-white/5">
        <div className="container text-center">
          <p className="text-sm text-muted-foreground">
            {isArabic ? "© 2025 منصة بيان. جميع الحقوق محفوظة." : "© 2025 Bayan. All rights reserved."}
          </p>
        </div>
      </footer>
    </div>
  )
}
