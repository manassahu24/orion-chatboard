import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Orion AI - Smart Sales & Support Assistant',
  description: 'AI-powered chatbot for Orion Ropes - 24/7 sales engineering and customer support',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased">{children}</body>
    </html>
  )
}
