import type { RankedQuote } from '../api/types'

interface RankedTableProps {
  quotes: RankedQuote[]
}

export function RankedTable({ quotes }: RankedTableProps) {
  if (quotes.length === 0) {
    return <p>No results.</p>
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Provider</th>
          <th>Recipient gets</th>
          <th>Total cost</th>
          <th>Exchange rate</th>
          <th>Fee</th>
          <th>Delivery</th>
        </tr>
      </thead>
      <tbody>
        {quotes.map((quote, index) => (
          <tr key={quote.provider}>
            <td>
              {quote.provider}
              {index === 0 && <span> (Best)</span>}
            </td>
            <td>{quote.receiveAmount}</td>
            <td>{quote.totalCost}</td>
            <td>{quote.exchangeRate}</td>
            <td>{quote.fee}</td>
            <td>
              {quote.deliveryMethod} &middot; {quote.deliveryTime}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
