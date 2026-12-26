import { useMutation, useQuery } from '@tanstack/react-query'
import { stockRecommendationApi } from '../services/stockRecommendationApi'
import type { AnalysisRequest } from '../types/stockRecommendationTypes'

export function useStockRecommendation(){return useMutation({mutationFn:(request:AnalysisRequest)=>stockRecommendationApi.analyze(request)})}
export function useStockHistory(ticker:string,period:string,enabled:boolean){return useQuery({queryKey:['history',ticker,period],queryFn:()=>stockRecommendationApi.history(ticker,period),enabled,staleTime:10*60*1000})}
export function useModelPerformance(enabled:boolean){return useQuery({queryKey:['performance'],queryFn:stockRecommendationApi.performance,enabled,retry:false})}
export function useBacktest(body:AnalysisRequest|null,enabled:boolean){return useQuery({queryKey:['backtest',body],queryFn:()=>stockRecommendationApi.backtest(body!),enabled:enabled&&body!==null,retry:false})}
