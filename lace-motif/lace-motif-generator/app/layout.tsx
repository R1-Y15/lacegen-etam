import type React from "react"
import type { Metadata } from "next"
import { Inter, Playfair_Display } from "next/font/google"
import { Analytics } from "@vercel/analytics/next"
import { Toaster } from "@/components/ui/toaster"
import "./globals.css"

const inter = Inter({ subsets: ["latin"] })
const playfair = Playfair_Display({
  subsets: ["latin"],
  variable: "--font-serif",
})

export const metadata: Metadata = {
  title: "Lace Atelier - Générateur de Motifs de Dentelle IA",
  description: "Créez des motifs de dentelle uniques avec l'intelligence artificielle",
    generator: 'v0.app'
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="fr" className="dark">
      <body className={`${inter.className} ${playfair.variable} font-sans antialiased noise`}>
        {children}
        <Toaster />
        <Analytics />
      </body>
    </html>
  )
}
