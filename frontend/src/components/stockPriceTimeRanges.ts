import type { HistoryPoint } from '../types/stockRecommendationTypes'

export type ChartTimeRange = '1D' | '1W' | '1M' | '3M' | '1Y' | '5Y'

export const STOCK_PRICE_TIME_RANGES: ChartTimeRange[] = ['1D', '1W', '1M', '3M', '1Y', '5Y']

const OBSERVATIONS_BY_RANGE: Record<ChartTimeRange, number> = {
  '1D': 2,
  '1W': 5,
  '1M': 22,
  '3M': 66,
  '1Y': 252,
  '5Y': Number.POSITIVE_INFINITY,
}

export function filterHistoryForRange(history: HistoryPoint[], range: ChartTimeRange) {
  return history.slice(-OBSERVATIONS_BY_RANGE[range])
}
