"use client"

import type React from "react"

import { ArrowRight, Sparkles, Wand2, Palette } from 'lucide-react'
import { Button } from "@/components/ui/button"
import Link from "next/link"

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background relative overflow-hidden">
      {/* Background gradient orbs */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 -left-32 w-96 h-96 bg-primary/20 rounded-full blur-3xl animate-float" />
        <div className="absolute bottom-1/4 -right-32 w-96 h-96 bg-accent/20 rounded-full blur-3xl animate-float-delayed" />
      </div>

      {/* Navigation without framer-motion */}
      <nav className="bg-card border-b border-border animate-fade-in-down">
        <div className="flex items-center justify-between max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-primary-foreground" />
            </div>
            <span className="text-lg font-semibold">Lace Atelier</span>
          </div>
          <Button asChild variant="default" size="sm">
            <Link href="/generator">Accéder à l'outil</Link>
          </Button>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="relative z-10 max-w-7xl mx-auto px-6">
        <div className="min-h-[calc(100vh-88px)] flex flex-col items-center justify-center text-center">
          {/* Sections with CSS animations */}
          <div className="space-y-8 animate-fade-in-up">
            {/* Badge */}
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-card animate-fade-in delay-200">
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="text-sm text-muted-foreground">Projet Etam × IA</span>
            </div>

            {/* Main heading */}
            <h1 className="text-6xl md:text-8xl font-serif font-bold tracking-tight max-w-4xl mx-auto animate-fade-in delay-300">
              Créez des motifs de <span className="text-gradient">dentelle uniques</span>
            </h1>

            {/* Description */}
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto leading-relaxed animate-fade-in delay-400">
              Transformez vos idées en motifs de dentelle sophistiqués grâce à l'intelligence artificielle. Génération
              depuis du texte ou des images d'inspiration.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center pt-4 animate-fade-in delay-500">
              <Button asChild size="lg" className="text-base gap-2 group">
                <Link href="/generator">
                  Lancer l'atelier
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </Link>
              </Button>
              <Button asChild variant="outline" size="lg" className="text-base bg-transparent">
                <Link href="#features">Découvrir les fonctionnalités</Link>
              </Button>
            </div>
          </div>

          {/* Feature cards at bottom */}
          <div
            id="features"
            className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-32 w-full max-w-4xl animate-fade-in delay-800"
          >
            <FeatureCard
              icon={<Wand2 className="w-6 h-6" />}
              title="Génération depuis texte"
              description="Décrivez votre vision et laissez l'IA créer des motifs de dentelle uniques"
            />
            <FeatureCard
              icon={<Palette className="w-6 h-6" />}
              title="Moodboard intelligent"
              description="Uploadez vos images d'inspiration pour générer des motifs harmonieux"
            />
          </div>
        </div>
      </main>
    </div>
  )
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode
  title: string
  description: string
}) {
  return (
    <div className="glass-card p-6 rounded-xl hover:bg-card/50 transition-all hover:scale-[1.02] group">
      <div className="text-primary mb-4 group-hover:scale-110 transition-transform inline-block">{icon}</div>
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <p className="text-sm text-muted-foreground leading-relaxed">{description}</p>
    </div>
  )
}
