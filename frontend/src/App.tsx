import { useState } from 'react'
import { compare } from './api/compare'
import type { CompareRequest, RankedQuote } from './api/types'
import { CompareForm } from './components/CompareForm'
import { RankedTable } from './components/RankedTable'

function App() {
  const [quotes, setQuotes] = useState<RankedQuote[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  async function handleSubmit(request: CompareRequest) {
    setIsLoading(true)
    setError(null)
    setQuotes(null)

    const result = await compare(request)

    if (result.ok) {
      setQuotes(result.quotes)
    } else {
      setError(result.error)
    }
    setIsLoading(false)
  }

  return (
    <main>
      <h1>Remittance Price Comparison</h1>
      <CompareForm onSubmit={handleSubmit} isLoading={isLoading} />
      {error && <p role="alert">{error}</p>}
      {quotes && <RankedTable quotes={quotes} />}
    </main>
  )
}

export default App
