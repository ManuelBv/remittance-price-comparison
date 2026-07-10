import { describe, expect, it, vi, afterEach } from 'vitest'
import { compare } from './compare'

describe('compare', () => {
  const originalFetch = globalThis.fetch

  afterEach(() => {
    globalThis.fetch = originalFetch
  })

  it('returns ok:true with ranked quotes on success', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({
        quotes: [
          {
            provider: 'Wise',
            receive_amount: '9600.00',
            total_cost: '400.00',
            exchange_rate: '19.8',
            fee: '10.00',
            delivery_method: 'BANK_TRANSFER',
            delivery_time: '1 day',
          },
        ],
      }),
    })

    const result = await compare({
      sendCountry: 'US',
      receiveCountry: 'MX',
      sendAmount: '500',
    })

    expect(result).toEqual({
      ok: true,
      quotes: [
        {
          provider: 'Wise',
          receiveAmount: '9600.00',
          totalCost: '400.00',
          exchangeRate: '19.8',
          fee: '10.00',
          deliveryMethod: 'BANK_TRANSFER',
          deliveryTime: '1 day',
        },
      ],
    })
  })

  it('sends the request body using snake_case fields the backend expects', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ quotes: [] }),
    })
    globalThis.fetch = fetchMock

    await compare({ sendCountry: 'UK', receiveCountry: 'IN', sendAmount: '250' })

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/compare'),
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({
          send_country: 'UK',
          receive_country: 'IN',
          send_amount: '250',
        }),
      }),
    )
  })

  it('returns ok:false with the server error message on a 502', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 502,
      json: async () => ({ error: 'one or more providers failed: Xoom' }),
    })

    const result = await compare({
      sendCountry: 'US',
      receiveCountry: 'MX',
      sendAmount: '500',
    })

    expect(result).toEqual({
      ok: false,
      error: 'one or more providers failed: Xoom',
    })
  })

  it('returns ok:false with a network error message when fetch throws', async () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'))

    const result = await compare({
      sendCountry: 'US',
      receiveCountry: 'MX',
      sendAmount: '500',
    })

    expect(result.ok).toBe(false)
    expect((result as { ok: false; error: string }).error).toMatch(/network/i)
  })
})
