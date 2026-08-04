import { Search } from 'lucide-react'
import { FormEvent, useState } from 'react'
import type { AnalysisRequest } from '../types/stockRecommendationTypes'

const suggestions=['AAPL','MSFT','NVDA','TSLA','RELIANCE.NS','TCS.NS']
export function StockSearchForm({onAnalyze,isLoading}:{onAnalyze:(request:AnalysisRequest)=>void;isLoading:boolean}){
  const [ticker,setTicker]=useState('AAPL');const [period,setPeriod]=useState<AnalysisRequest['period']>('2y');const [horizon,setHorizon]=useState(5);const [error,setError]=useState('')
  function submit(event:FormEvent){event.preventDefault();const normalized=ticker.trim().toUpperCase();if(!/^[A-Z0-9][A-Z0-9.\-^=]{0,14}$/.test(normalized)){setError('Enter a valid ticker such as AAPL or RELIANCE.NS.');return}setError('');onAnalyze({ticker:normalized,period,prediction_horizon:horizon,buy_threshold:.02,sell_threshold:-.02})}
  return <form className="search-panel" onSubmit={submit}>
    <div className="ticker-field"><Search size={17}/><label htmlFor="ticker">Instrument</label><input id="ticker" value={ticker} onChange={e=>setTicker(e.target.value)} autoComplete="off" spellCheck={false}/></div>
    <label>History<select value={period} onChange={e=>setPeriod(e.target.value as AnalysisRequest['period'])}><option value="6mo">6 months</option><option value="1y">1 year</option><option value="2y">2 years</option><option value="5y">5 years</option><option value="max">Maximum</option></select></label>
    <label>Horizon<select value={horizon} onChange={e=>setHorizon(Number(e.target.value))}><option value={1}>1 day</option><option value={5}>5 days</option><option value={10}>10 days</option><option value={20}>20 days</option></select></label>
    <button disabled={isLoading}>{isLoading?'Analyzing…':'Analyze security'}</button>
    <div className="suggestions" aria-label="Suggested tickers">{suggestions.map(item=><button type="button" key={item} onClick={()=>setTicker(item)}>{item}</button>)}</div>
    {error&&<p className="form-error" role="alert">{error}</p>}
  </form>
}

