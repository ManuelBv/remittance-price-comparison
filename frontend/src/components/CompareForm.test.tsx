import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { CompareForm } from './CompareForm'

describe('CompareForm', () => {
  it('calls onSubmit with the selected corridor and amount', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn()
    render(<CompareForm onSubmit={onSubmit} isLoading={false} />)

    await user.selectOptions(screen.getByLabelText(/from/i), 'UK')
    await user.selectOptions(screen.getByLabelText(/to/i), 'IN')
    await user.clear(screen.getByLabelText(/amount/i))
    await user.type(screen.getByLabelText(/amount/i), '250')
    await user.click(screen.getByRole('button', { name: /compare/i }))

    expect(onSubmit).toHaveBeenCalledWith({
      sendCountry: 'UK',
      receiveCountry: 'IN',
      sendAmount: '250',
    })
  })

  it('disables the submit button while loading', () => {
    render(<CompareForm onSubmit={vi.fn()} isLoading={true} />)

    expect(screen.getByRole('button', { name: /comparing/i })).toBeDisabled()
  })

  it('does not submit when amount is zero or empty', async () => {
    const user = userEvent.setup()
    const onSubmit = vi.fn()
    render(<CompareForm onSubmit={onSubmit} isLoading={false} />)

    await user.clear(screen.getByLabelText(/amount/i))
    await user.click(screen.getByRole('button', { name: /compare/i }))

    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('only offers send-only countries in the From dropdown', () => {
    render(<CompareForm onSubmit={vi.fn()} isLoading={false} />)

    const fromSelect = screen.getByLabelText(/from/i) as HTMLSelectElement
    const options = Array.from(fromSelect.options).map((o) => o.value)

    expect(options).toEqual(['US', 'UK', 'CA', 'RO'])
  })

  it('offers all receive countries in the To dropdown', () => {
    render(<CompareForm onSubmit={vi.fn()} isLoading={false} />)

    const toSelect = screen.getByLabelText(/to/i) as HTMLSelectElement
    const options = Array.from(toSelect.options).map((o) => o.value)

    expect(options).toEqual(['US', 'UK', 'CA', 'RO', 'MX', 'IN'])
  })
})
