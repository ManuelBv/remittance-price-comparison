export const SEND_COUNTRIES = ['US', 'UK', 'CA', 'RO'] as const
export const RECEIVE_COUNTRIES = ['US', 'UK', 'CA', 'RO', 'MX', 'IN'] as const

export type SendCountry = (typeof SEND_COUNTRIES)[number]
export type ReceiveCountry = (typeof RECEIVE_COUNTRIES)[number]

export const COUNTRY_NAMES: Record<ReceiveCountry, string> = {
  US: 'United States',
  UK: 'United Kingdom',
  CA: 'Canada',
  RO: 'Romania',
  MX: 'Mexico',
  IN: 'India',
}

export interface CompareRequest {
  sendCountry: SendCountry
  receiveCountry: ReceiveCountry
  sendAmount: string
}

export interface RankedQuote {
  provider: string
  receiveAmount: string
  totalCost: string
  exchangeRate: string
  fee: string
  deliveryMethod: string
  deliveryTime: string
}

export interface CompareSuccess {
  ok: true
  quotes: RankedQuote[]
}

export interface CompareFailure {
  ok: false
  error: string
}

export type CompareResult = CompareSuccess | CompareFailure
