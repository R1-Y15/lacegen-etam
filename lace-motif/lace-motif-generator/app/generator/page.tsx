"use client"

import { useState } from "react"
import { TextGenerationForm } from "@/components/text-generation-form"
import { MoodboardUploadForm } from "@/components/moodboard-upload-form"
import { GenerationResults } from "@/components/generation-results"
import { Sparkles, ArrowLeft } from 'lucide-react'
import { Button } from "@/components/ui/button"
import Link from "next/link"

export default function GeneratorPage() {
  const [results, setResults] = useState<any>(null)
  const [isLoading, setIsLoading] = useState(false)

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button asChild variant="ghost" size="sm">
                <Link href="/" className="gap-2">
                  <ArrowLeft className="w-4 h-4" />
                  Accueil
                </Link>
              </Button>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-primary-foreground" />
                </div>
                <h1 className="text-xl font-semibold">Générateur de Dentelle</h1>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8 animate-fade-in-up">
          <TextGenerationForm onGenerate={setResults} isLoading={isLoading} setIsLoading={setIsLoading} />
          <MoodboardUploadForm onGenerate={setResults} isLoading={isLoading} setIsLoading={setIsLoading} />
        </div>

        {results && (
          <div className="animate-fade-in-up delay-200">
            <GenerationResults data={results} />
          </div>
        )}
      </main>
    </div>
  )
}
