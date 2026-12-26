import type { AnalysisRequest, BacktestResult, HistoryPoint, ModelPerformance, RecommendationResult } from '../types/stockRecommendationTypes'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api'
async function request<T>(path:string, options?:RequestInit):Promise<T>{
  const response=await fetch(`${API_BASE_URL}${path}`,{...options,headers:{'Content-Type':'application/json',...options?.headers}})
  if(!response.ok){const body=await response.json().catch(()=>null);throw new Error(body?.error?.message ?? `Request failed (${response.status})`)}
  return response.json() as Promise<T>
}
export const stockRecommendationApi={
  analyze:(body:AnalysisRequest)=>request<RecommendationResult>('/recommendations/generate',{method:'POST',body:JSON.stringify(body)}),
  backtest:(body:AnalysisRequest)=>request<BacktestResult>('/backtests/run',{method:'POST',body:JSON.stringify(body)}),
  history:(ticker:string,period:string)=>request<HistoryPoint[]>(`/stocks/${encodeURIComponent(ticker)}/history?period=${period}`),
  performance:()=>request<ModelPerformance>('/models/performance'),
}

