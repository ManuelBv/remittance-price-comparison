import type { CompareRequest, CompareResult } from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export async function compare(request: CompareRequest): Promise<CompareResult> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/compare`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        send_country: request.sendCountry,
        receive_country: request.receiveCountry,
        send_amount: request.sendAmount,
      }),
    })
  } catch {
    return { ok: false, error: 'Network error: could not reach the comparison service.' }
  }

  const body = await response.json()

  if (!response.ok) {
    return { ok: false, error: body.error ?? `Request failed with status ${response.status}` }
  }

  return {
    ok: true,
    quotes: body.quotes.map((q: Record<string, string>) => ({
      provider: q.provider,
      receiveAmount: q.receive_amount,
      totalCost: q.total_cost,
      exchangeRate: q.exchange_rate,
      fee: q.fee,
      deliveryMethod: q.delivery_method,
      deliveryTime: q.delivery_time,
    })),
  }
}
