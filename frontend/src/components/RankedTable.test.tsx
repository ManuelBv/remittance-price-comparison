import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { RankedTable } from './RankedTable'
import type { RankedQuote } from '../api/types'

const quotes: RankedQuote[] = [
  {
    provider: 'Wise',
    receiveAmount: '9600.00',
    totalCost: '400.00',
    exchangeRate: '19.8',
    fee: '10.00',
    deliveryMethod: 'BANK_TRANSFER',
    deliveryTime: '1 day',
  },
  {
    provider: 'Remitly',
    receiveAmount: '9500.00',
    totalCost: '500.00',
    exchangeRate: '19.6',
    fee: '5.00',
    deliveryMethod: 'bank_deposit',
    deliveryTime: 'minutes',
  },
]

describe('RankedTable', () => {
  it('renders one row per quote in the order given', () => {
    render(<RankedTable quotes={quotes} />)

    const rows = screen.getAllByRole('row')
    // header row + 2 data rows
    expect(rows).toHaveLength(3)
    expect(rows[1]).toHaveTextContent('Wise')
    expect(rows[2]).toHaveTextContent('Remitly')
  })

  it('marks the first row as the best/cheapest option', () => {
    render(<RankedTable quotes={quotes} />)

    const rows = screen.getAllByRole('row')
    expect(rows[1]).toHaveTextContent(/best/i)
    expect(rows[2]).not.toHaveTextContent(/best/i)
  })

  it('shows an empty state when there are no quotes', () => {
    render(<RankedTable quotes={[]} />)

    expect(screen.getByText(/no results/i)).toBeInTheDocument()
  })
})
