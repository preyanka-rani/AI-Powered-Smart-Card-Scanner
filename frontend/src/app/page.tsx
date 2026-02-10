'use client'

import CardScanner from '@/components/CardScanner'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            AI Card Scanner
          </h1>
          <p className="text-gray-600">
            Scan visiting cards, ID cards, and NID cards with AI-powered text extraction
          </p>
        </div>
        <CardScanner />
      </div>
    </main>
  )
}
