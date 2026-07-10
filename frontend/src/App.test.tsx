import { describe, expect, it, vi, afterEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from './App'
import * as compareApi from './api/compare'

describe('App', () => {
  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('shows a ranked table after a successful comparison', async () => {
    vi.spyOn(compareApi, 'compare').mockResolvedValue({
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
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: /compare/i }))

    await waitFor(() => {
      expect(screen.getByText('Wise')).toBeInTheDocument()
    })
  })

  it('shows the error message and no table when the comparison fails', async () => {
    vi.spyOn(compareApi, 'compare').mockResolvedValue({
      ok: false,
      error: 'one or more providers failed: Xoom',
    })
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: /compare/i }))

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent(/one or more providers failed/i)
    })
    expect(screen.queryByRole('table')).not.toBeInTheDocument()
  })

  it('clears a previous error when a new comparison is submitted', async () => {
    vi.spyOn(compareApi, 'compare')
      .mockResolvedValueOnce({ ok: false, error: 'network error' })
      .mockResolvedValueOnce({
        ok: true,
        quotes: [
          {
            provider: 'Wise',
            receiveAmount: '100',
            totalCost: '5',
            exchangeRate: '1',
            fee: '1',
            deliveryMethod: 'x',
            deliveryTime: 'y',
          },
        ],
      })
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: /compare/i }))
    await waitFor(() => expect(screen.getByRole('alert')).toBeInTheDocument())

    await user.click(screen.getByRole('button', { name: /compare/i }))
    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })
})
