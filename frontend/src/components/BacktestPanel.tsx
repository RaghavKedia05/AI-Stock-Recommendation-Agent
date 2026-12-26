import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { BacktestResult, StrategyName } from '../types/stockRecommendationTypes'

const STRATEGIES: { key: StrategyName; label: string; color: string }[] = [
  { key: 'model', label: 'ML model', color: '#72d6a0' },
  { key: 'rules', label: 'Simple rules', color: '#e4b85b' },
  { key: 'buy_and_hold', label: 'Buy and hold', color: '#9fb0ff' },
]
const percent = (value: number) => `${value > 0 ? '+' : ''}${(value * 100).toFixed(1)}%`

function verdict({ strategies }: BacktestResult) {
  const model = strategies.model.total_return
  const beaten = STRATEGIES.filter(({ key }) => key !== 'model' && model > strategies[key].total_return)
  if (beaten.length === 2) return 'The model beat both simple alternatives over this period.'
  if (beaten.length === 1) return `The model beat ${beaten[0].label.toLowerCase()} but not the other alternative.`
  return 'The model did not beat either simple alternative over this period.'
}

export function BacktestPanel({ backtest, error }: { backtest?: BacktestResult; error?: Error | null }) {
  return (
    <section className="backtest-panel">
      <span className="eyebrow">Backtest on unseen days</span>
      <h2>Would following the signals have worked?</h2>
      {error && <p role="alert">{error.message}</p>}
      {!backtest && !error && <p>Calculating…</p>}
      {backtest && (
        <>
          <p>
            <strong>{verdict(backtest)}</strong> {backtest.start_date} to {backtest.end_date}, {backtest.trading_days}{' '}
            trading days the model was not trained on.
          </p>
          <div className="backtest-chart">
            <ResponsiveContainer>
              <LineChart data={backtest.equity}>
                <CartesianGrid stroke="#202522" vertical={false} />
                <XAxis dataKey="date" stroke="#89928c" fontSize={10} minTickGap={50} />
                <YAxis stroke="#89928c" fontSize={10} domain={['auto', 'auto']} tickFormatter={(v: number) => percent(v - 1)} />
                <Tooltip contentStyle={{ background: '#141916', border: '1px solid #272d29' }} formatter={(v: number) => percent(v - 1)} />
                <Legend />
                {STRATEGIES.map(({ key, label, color }) => (
                  <Line key={key} dataKey={key} name={label} stroke={color} dot={false} strokeWidth={2} isAnimationActive={false} />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
          <table className="backtest-table">
            <thead>
              <tr><th>Strategy</th><th>Return</th><th>Worst fall</th><th>Sharpe ratio</th><th>Trades</th></tr>
            </thead>
            <tbody>
              {STRATEGIES.map(({ key, label }) => {
                const row = backtest.strategies[key]
                return (
                  <tr key={key}>
                    <th scope="row">{label}</th>
                    <td>{percent(row.total_return)}</td>
                    <td>{percent(row.max_drawdown)}</td>
                    <td>{row.sharpe_ratio.toFixed(2)}</td>
                    <td>{row.trades}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
          <p className="method-note">
            Trades happen the day after each signal and cost {(backtest.cost_bps / 100).toFixed(2)}% per position change.
            SELL means betting on a fall. Dividends, taxes, borrowing fees and price gaps are not included. One short period for one stock proves little.
          </p>
        </>
      )}
    </section>
  )
}
