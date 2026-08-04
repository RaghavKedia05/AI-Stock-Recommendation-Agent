import { describe, expect, it } from 'vitest'
import { filterHistoryForRange } from './stockPriceTimeRanges'
import type { HistoryPoint } from '../types/stockRecommendationTypes'

const history = Array.from({ length: 1300 }, (_, index): HistoryPoint => ({
  date: new Date(2020, 0, index + 1).toISOString(),
  open: index,
  high: index,
  low: index,
  close: index,
  adjusted_close: index,
  volume: index,
}))

describe('stock price time ranges', () => {
  it.each([
    ['1D', 2],
    ['1W', 5],
    ['1M', 22],
    ['3M', 66],
    ['1Y', 252],
    ['5Y', 1300],
  ] as const)('filters %s to the expected trading observations', (range, expected) => {
    expect(filterHistoryForRange(history, range)).toHaveLength(expected)
  })
})
