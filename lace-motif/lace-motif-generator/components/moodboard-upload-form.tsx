"use client"

import type React from "react"
import { useState, useCallback } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Button } from "@/components/ui/button"
import { Loader2, Upload, X, Palette } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

interface MoodboardUploadFormProps {
  onGenerate: (data: any) => void
  isLoading: boolean
  setIsLoading: (loading: boolean) => void
}

export function MoodboardUploadForm({ onGenerate, isLoading, setIsLoading }: MoodboardUploadFormProps) {
  const { toast } = useToast()
  const [images, setImages] = useState<File[]>([])
  const [trend, setTrend] = useState("")
  const [prompt, setPrompt] = useState("")
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }, [])

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      e.stopPropagation()
      setDragActive(false)

      const files = Array.from(e.dataTransfer.files).filter((file) => file.type.startsWith("image/"))

      if (files.length + images.length > 4) {
        toast({
          variant: "destructive",
          title: "Trop de fichiers",
          description: "Vous pouvez uploader un maximum de 4 images",
        })
        return
      }

      setImages((prev) => [...prev, ...files].slice(0, 4))
    },
    [images.length, toast],
  )

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []).filter((file) => file.type.startsWith("image/"))

    if (files.length + images.length > 4) {
      toast({
        variant: "destructive",
        title: "Trop de fichiers",
        description: "Vous pouvez uploader un maximum de 4 images",
      })
      return
    }

    setImages((prev) => [...prev, ...files].slice(0, 4))
  }

  const removeImage = (index: number) => {
    setImages((prev) => prev.filter((_, i) => i !== index))
  }

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + " o"
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " Ko"
    return (bytes / (1024 * 1024)).toFixed(1) + " Mo"
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (images.length === 0) {
      toast({
        variant: "destructive",
        title: "Aucune image sélectionnée",
        description: "Veuillez uploader au moins une image",
      })
      return
    }

    setIsLoading(true)

    try {
      const formData = new FormData()
      images.forEach((image) => {
        formData.append("images", image)
      })
      if (trend) formData.append("trend", trend)
      if (prompt) formData.append("prompt", prompt)

      const response = await fetch("http://localhost:8000/api/generate-moodboard", {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Erreur API: ${response.statusText}`)
      }

      const data = await response.json()
      onGenerate(data)
      toast({
        title: "Génération réussie",
        description: `Motifs générés depuis ${images.length} image(s)`,
      })
    } catch (error) {
      toast({
        variant: "destructive",
        title: "Échec de la génération",
        description: error instanceof Error ? error.message : "Impossible de générer depuis le moodboard",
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
          <Palette className="w-5 h-5 text-accent" />
          Génération depuis moodboard
        </CardTitle>
        <CardDescription>Uploadez des images d'inspiration pour créer des motifs harmonieux</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Dropzone */}
          <div className="space-y-3">
            <Label>Images (1-4)</Label>
            <div
              className={`relative border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                dragActive ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
              } ${images.length >= 4 ? "opacity-50 pointer-events-none" : ""}`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                multiple
                accept="image/*"
                onChange={handleFileInput}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                disabled={images.length >= 4}
              />
              <Upload className="w-8 h-8 mx-auto mb-2 text-muted-foreground" />
              <p className="text-sm text-muted-foreground">
                Glissez-déposez vos images ici, ou cliquez pour sélectionner
              </p>
              <p className="text-xs text-muted-foreground mt-1">{images.length} / 4 images uploadées</p>
            </div>
          </div>

          {/* Thumbnails */}
          {images.length > 0 && (
            <div className="grid grid-cols-2 gap-3">
              {images.map((image, index) => (
                <div
                  key={index}
                  className="relative group rounded-lg overflow-hidden bg-secondary/50 border border-border"
                >
                  <img
                    src={URL.createObjectURL(image) || "/placeholder.svg"}
                    alt={`Upload ${index + 1}`}
                    className="w-full h-32 object-cover"
                  />
                  <div className="absolute inset-0 bg-black/60 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                    <Button
                      type="button"
                      variant="destructive"
                      size="sm"
                      onClick={() => removeImage(index)}
                      className="gap-1"
                    >
                      <X className="w-3 h-3" />
                      Retirer
                    </Button>
                  </div>
                  <div className="absolute bottom-0 left-0 right-0 bg-black/70 text-white text-xs p-2">
                    <p className="truncate">{image.name}</p>
                    <p className="text-muted-foreground">{formatFileSize(image.size)}</p>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Optional Trend */}
          <div className="space-y-2">
            <Label htmlFor="moodboard-trend">Style tendance (Optionnel)</Label>
            <Input
              id="moodboard-trend"
              placeholder="Art Déco estival"
              value={trend}
              onChange={(e) => setTrend(e.target.value)}
              className="bg-secondary/50"
            />
          </div>

          {/* Optional Prompt */}
          <div className="space-y-2">
            <Label htmlFor="moodboard-prompt">Description additionnelle (Optionnel)</Label>
            <Textarea
              id="moodboard-prompt"
              placeholder="Instructions supplémentaires pour la génération..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="bg-secondary/50 min-h-20 resize-none"
            />
          </div>

          {/* Submit Button */}
          <Button
            type="submit"
            className="w-full bg-accent hover:bg-accent/90 text-accent-foreground"
            disabled={isLoading || images.length === 0}
          >
            {isLoading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Génération...
              </>
            ) : (
              <>
                <Upload className="mr-2 h-4 w-4" />
                Générer depuis le moodboard
              </>
            )}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
