"use client"

import type React from "react"
import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { Loader2, Wand2 } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

interface TextGenerationFormProps {
  onGenerate: (data: any) => void
  isLoading: boolean
  setIsLoading: (loading: boolean) => void
}

export function TextGenerationForm({ onGenerate, isLoading, setIsLoading }: TextGenerationFormProps) {
  const { toast } = useToast()
  const [trend, setTrend] = useState("")
  const [prompt, setPrompt] = useState("")
  const [negativePrompt, setNegativePrompt] = useState("")
  const [numImages, setNumImages] = useState(2)
  const [guidanceScale, setGuidanceScale] = useState([7.5])
  const [inferenceSteps, setInferenceSteps] = useState(30)
  const [seed, setSeed] = useState("")

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)

    try {
      const payload = {
        trend: trend || undefined,
        prompt,
        negative_prompt: negativePrompt || undefined,
        num_images: numImages,
        guidance_scale: guidanceScale[0],
        inference_steps: inferenceSteps,
        seed: seed ? Number.parseInt(seed) : undefined,
      }

      const response = await fetch("http://localhost:8000/api/generate-text", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      })

      if (!response.ok) {
        throw new Error(`Erreur API: ${response.statusText}`)
      }

      const data = await response.json()
      onGenerate(data)
      toast({
        title: "Génération réussie",
        description: `${data.images?.length || 0} motif(s) généré(s) avec succès`,
      })
    } catch (error) {
      toast({
        variant: "destructive",
        title: "Échec de la génération",
        description: error instanceof Error ? error.message : "Impossible de générer les images",
      })
      console.error("Erreur de génération:", error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Card className="glass-card">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-lg">
          <Wand2 className="w-5 h-5 text-primary" />
          Génération depuis texte
        </CardTitle>
        <CardDescription>Décrivez votre vision pour créer des motifs de dentelle</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Trend Input */}
          <div className="space-y-2">
            <Label htmlFor="trend">Style tendance</Label>
            <Input
              id="trend"
              placeholder="Art Déco estival"
              value={trend}
              onChange={(e) => setTrend(e.target.value)}
              className="bg-secondary/50"
            />
          </div>

          {/* Prompt Textarea */}
          <div className="space-y-2">
            <Label htmlFor="prompt">Description *</Label>
            <Textarea
              id="prompt"
              placeholder="Décrivez le motif de dentelle que vous imaginez..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              required
              className="bg-secondary/50 min-h-24 resize-none"
            />
          </div>

          {/* Negative Prompt */}
          <div className="space-y-2">
            <Label htmlFor="negative-prompt">Éléments à éviter</Label>
            <Input
              id="negative-prompt"
              placeholder="Éléments à exclure..."
              value={negativePrompt}
              onChange={(e) => setNegativePrompt(e.target.value)}
              className="bg-secondary/50"
            />
          </div>

          {/* Number of Images */}
          <div className="space-y-2">
            <Label htmlFor="num-images">Nombre d'images : {numImages}</Label>
            <Input
              id="num-images"
              type="number"
              min={1}
              max={4}
              value={numImages}
              onChange={(e) => setNumImages(Number.parseInt(e.target.value) || 1)}
              className="bg-secondary/50"
            />
          </div>

          {/* Guidance Scale Slider */}
          <div className="space-y-3">
            <Label htmlFor="guidance-scale">Échelle de guidage : {guidanceScale[0].toFixed(1)}</Label>
            <Slider
              id="guidance-scale"
              min={1}
              max={20}
              step={0.5}
              value={guidanceScale}
              onValueChange={setGuidanceScale}
              className="py-2"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>1</span>
              <span>20</span>
            </div>
          </div>

          {/* Inference Steps */}
          <div className="space-y-2">
            <Label htmlFor="inference-steps">Étapes d'inférence : {inferenceSteps}</Label>
            <Input
              id="inference-steps"
              type="number"
              min={10}
              max={80}
              value={inferenceSteps}
              onChange={(e) => setInferenceSteps(Number.parseInt(e.target.value) || 30)}
              className="bg-secondary/50"
            />
          </div>

          {/* Seed */}
          <div className="space-y-2">
            <Label htmlFor="seed">Seed (Optionnel)</Label>
            <Input
              id="seed"
              type="number"
              placeholder="Graine aléatoire pour la reproductibilité"
              value={seed}
              onChange={(e) => setSeed(e.target.value)}
              className="bg-secondary/50"
            />
          </div>

          {/* Submit Button */}
          <Button
            type="submit"
            className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
            disabled={isLoading}
          >
            {isLoading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Génération...
              </>
            ) : (
              <>
                <Wand2 className="mr-2 h-4 w-4" />
                Générer depuis le texte
              </>
            )}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
