import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { StockSearchForm } from './StockSearchForm'

describe('StockSearchForm', () => {
  it('validates an unsafe ticker', async () => {
    render(<StockSearchForm onAnalyze={vi.fn()} isLoading={false} />)
    const input = screen.getByLabelText('Instrument')
    await userEvent.clear(input)
    await userEvent.type(input, '../bad')
    await userEvent.click(screen.getByRole('button', { name: 'Analyze security' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Enter a valid ticker')
  })

  it('normalizes and submits a supported Indian ticker', async () => {
    const analyze = vi.fn()
    render(<StockSearchForm onAnalyze={analyze} isLoading={false} />)
    const input = screen.getByLabelText('Instrument')
    await userEvent.clear(input)
    await userEvent.type(input, 'reliance.ns')
    await userEvent.click(screen.getByRole('button', { name: 'Analyze security' }))
    expect(analyze).toHaveBeenCalledWith(expect.objectContaining({ ticker: 'RELIANCE.NS' }))
  })
})
