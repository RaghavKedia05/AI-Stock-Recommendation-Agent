import { useMemo, useState } from 'react'
import {
  Area,
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { HistoryPoint } from '../types/stockRecommendationTypes'
import { filterHistoryForRange, STOCK_PRICE_TIME_RANGES, type ChartTimeRange } from './stockPriceTimeRanges'

function movingAverage(values: number[], window: number, index: number) {
  if (index < window - 1) return undefined
  return values.slice(index - window + 1, index + 1).reduce((sum, value) => sum + value, 0) / window
}

export function StockPriceChart({ history, ticker }: { history: HistoryPoint[]; ticker: string }) {
  const [timeRange, setTimeRange] = useState<ChartTimeRange>('1Y')
  const [showSma, setShowSma] = useState(true)
  const [showVolume, setShowVolume] = useState(true)

  const completeSeries = useMemo(() => {
    const closes = history.map((point) => point.close)
    return history.map((point, index) => ({
      ...point,
      label: new Date(point.date).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }),
      sma20: movingAverage(closes, 20, index),
      sma50: movingAverage(closes, 50, index),
    }))
  }, [history])

  const chartData = useMemo(
    () => filterHistoryForRange(completeSeries, timeRange),
    [completeSeries, timeRange],
  )

  return <section className="chart-panel">
    <div className="section-heading chart-heading">
      <div>
        <span className="eyebrow">{ticker} · price performance</span>
        <h2>{ticker} stock price graph</h2>
      </div>
      <div className="time-range-control" aria-label="Stock price time range">
        {STOCK_PRICE_TIME_RANGES.map((range) => <button
          type="button"
          key={range}
          className={timeRange === range ? 'active' : ''}
          aria-pressed={timeRange === range}
          onClick={() => setTimeRange(range)}
        >{range}</button>)}
      </div>
    </div>
    <div className="chart-toolbar">
      <div className="chart-legend">
        <span className="close-price-key">Close price</span>
        {showSma && <><span className="sma20-key">SMA 20</span><span className="sma50-key">SMA 50</span></>}
        {showVolume && <span className="volume-key">Volume</span>}
      </div>
      <div className="toggles">
        <button aria-pressed={showSma} onClick={() => setShowSma(!showSma)}>Moving averages</button>
        <button aria-pressed={showVolume} onClick={() => setShowVolume(!showVolume)}>Volume</button>
      </div>
    </div>
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={{ top: 12, right: 4, left: 4, bottom: 0 }}>
          <defs><linearGradient id="priceFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#72d6a0" stopOpacity=".22"/><stop offset="1" stopColor="#72d6a0" stopOpacity="0"/></linearGradient></defs>
          <CartesianGrid stroke="#242a27" vertical={false}/>
          <XAxis dataKey="label" minTickGap={42} tick={{ fill: '#737c76', fontSize: 11 }} axisLine={false} tickLine={false}/>
          <YAxis yAxisId="price" domain={['auto', 'auto']} orientation="right" tick={{ fill: '#737c76', fontSize: 11 }} tickFormatter={(value: number) => value.toLocaleString(undefined, { maximumFractionDigits: 2 })} axisLine={false} tickLine={false}/>
          <YAxis yAxisId="volume" hide domain={[0, (maximum: number) => maximum * 4]}/>
          <Tooltip contentStyle={{ background: '#101412', border: '1px solid #303733', borderRadius: 4 }} labelStyle={{ color: '#aeb7b1' }}/>
          <Area name="Close price" yAxisId="price" type="monotone" dataKey="close" stroke="#72d6a0" fill="url(#priceFill)" strokeWidth={2} dot={timeRange === '1D'}/>
          {showSma && <Line name="SMA 20" yAxisId="price" type="monotone" dataKey="sma20" stroke="#e4b85b" strokeWidth={1} dot={false}/>}
          {showSma && <Line name="SMA 50" yAxisId="price" type="monotone" dataKey="sma50" stroke="#8c9df0" strokeWidth={1} dot={false}/>}
          {showVolume && <Bar name="Volume" yAxisId="volume" dataKey="volume" fill="#39423d"/>}
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  </section>
}
