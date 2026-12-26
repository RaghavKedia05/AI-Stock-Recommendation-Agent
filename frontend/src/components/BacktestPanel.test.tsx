import { render, screen } from '@testing-library/react'
import { beforeAll, describe, expect, it } from 'vitest'
import type { BacktestResult } from '../types/stockRecommendationTypes'
import { BacktestPanel } from './BacktestPanel'

const summary = (total_return: number) => ({ total_return, max_drawdown: -0.1, sharpe_ratio: 1, trades: 3 })
const backtest = (model: number): BacktestResult => ({
  ticker: 'TEST', model_name: 'Random Forest', start_date: '2024-01-01', end_date: '2024-03-01', trading_days: 40, cost_bps: 10,
  strategies: { model: summary(model), rules: summary(0.02), buy_and_hold: summary(0.05) },
  equity: [{ date: '2024-01-01', model: 1, rules: 1, buy_and_hold: 1 }],
})

describe('BacktestPanel', () => {
  beforeAll(() => {
    globalThis.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} }
  })
  it('says plainly when the model loses to both alternatives', () => {
    render(<BacktestPanel backtest={backtest(-0.03)} />)
    expect(screen.getByText(/did not beat either/)).toBeInTheDocument()
    expect(screen.getByText('-3.0%')).toBeInTheDocument()
  })
  it('names the alternative the model beat', () => {
    render(<BacktestPanel backtest={backtest(0.03)} />)
    expect(screen.getByText(/beat simple rules but not/)).toBeInTheDocument()
  })
  it('shows why a backtest could not run', () => {
    render(<BacktestPanel error={new Error('Choose a longer period to run a backtest.')} />)
    expect(screen.getByRole('alert')).toHaveTextContent('longer period')
  })
})
