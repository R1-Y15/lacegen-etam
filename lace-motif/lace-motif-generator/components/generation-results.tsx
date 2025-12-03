"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Download, Sparkles } from "lucide-react"

interface GenerationResultsProps {
  data: any
}

export function GenerationResults({ data }: GenerationResultsProps) {
  if (!data) return null

  const handleDownload = (imagePath: string) => {
    window.open(`http://localhost:8000${imagePath}`, "_blank")
  }

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="flex items-center gap-2">
        <Sparkles className="w-5 h-5 text-primary" />
        <h2 className="text-2xl font-serif font-bold">Résultats de génération</h2>
      </div>

      {/* Metadata Card */}
      <Card className="glass-card">
        <CardHeader>
          <CardTitle className="text-base">Détails de génération</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {data.prompt && (
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-1">Description</p>
              <p className="text-sm text-foreground leading-relaxed">{data.prompt}</p>
            </div>
          )}
          {data.negative_prompt && (
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-1">Éléments exclus</p>
              <p className="text-sm text-foreground leading-relaxed">{data.negative_prompt}</p>
            </div>
          )}
          {data.seed !== undefined && (
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-1">Seed</p>
              <Badge variant="secondary" className="font-mono">
                {data.seed}
              </Badge>
            </div>
          )}
          {data.captions && data.captions.length > 0 && (
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-2">Descripteurs d'image</p>
              <div className="flex flex-wrap gap-2">
                {data.captions.map((caption: string, index: number) => (
                  <Badge key={index} variant="outline" className="text-xs">
                    {caption}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Generated Images */}
      {data.images && data.images.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {data.images.map((imagePath: string, index: number) => (
            <Card key={index} className="glass-card overflow-hidden group">
              <CardHeader className="pb-3">
                <CardTitle className="text-base">Motif de dentelle {index + 1}</CardTitle>
                <CardDescription>Motif généré</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="relative aspect-square rounded-lg overflow-hidden bg-secondary/30 border border-border">
                  <img
                    src={`http://localhost:8000${imagePath}`}
                    alt={`Motif de dentelle généré ${index + 1}`}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                  />
                </div>
                <Button variant="outline" className="w-full bg-transparent" onClick={() => handleDownload(imagePath)}>
                  <Download className="mr-2 h-4 w-4" />
                  Télécharger l'image
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Raw JSON Response */}
      <Card className="bg-muted/20">
        <CardHeader>
          <CardTitle className="text-sm font-mono">Réponse API</CardTitle>
        </CardHeader>
        <CardContent>
          <pre className="text-xs overflow-auto max-h-64 p-4 rounded bg-secondary/50 border border-border">
            {JSON.stringify(data, null, 2)}
          </pre>
        </CardContent>
      </Card>
    </div>
  )
}
