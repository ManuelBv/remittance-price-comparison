import { useState } from 'react'
import type { FormEvent } from 'react'
import {
  COUNTRY_NAMES,
  RECEIVE_COUNTRIES,
  SEND_COUNTRIES,
  type CompareRequest,
  type ReceiveCountry,
  type SendCountry,
} from '../api/types'

interface CompareFormProps {
  onSubmit: (request: CompareRequest) => void
  isLoading: boolean
}

export function CompareForm({ onSubmit, isLoading }: CompareFormProps) {
  const [sendCountry, setSendCountry] = useState<SendCountry>('US')
  const [receiveCountry, setReceiveCountry] = useState<ReceiveCountry>('MX')
  const [sendAmount, setSendAmount] = useState('500')

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const amount = Number(sendAmount)
    if (!sendAmount || Number.isNaN(amount) || amount <= 0) {
      return
    }

    onSubmit({ sendCountry, receiveCountry, sendAmount })
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="send-country">From</label>
      <select
        id="send-country"
        value={sendCountry}
        onChange={(e) => setSendCountry(e.target.value as SendCountry)}
      >
        {SEND_COUNTRIES.map((code) => (
          <option key={code} value={code}>
            {COUNTRY_NAMES[code]}
          </option>
        ))}
      </select>

      <label htmlFor="receive-country">To</label>
      <select
        id="receive-country"
        value={receiveCountry}
        onChange={(e) => setReceiveCountry(e.target.value as ReceiveCountry)}
      >
        {RECEIVE_COUNTRIES.map((code) => (
          <option key={code} value={code}>
            {COUNTRY_NAMES[code]}
          </option>
        ))}
      </select>

      <label htmlFor="send-amount">Amount</label>
      <input
        id="send-amount"
        type="number"
        min="0"
        step="0.01"
        value={sendAmount}
        onChange={(e) => setSendAmount(e.target.value)}
      />

      <button type="submit" disabled={isLoading}>
        {isLoading ? 'Comparing…' : 'Compare'}
      </button>
    </form>
  )
}
