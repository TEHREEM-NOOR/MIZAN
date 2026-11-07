import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import ErrorState from './ErrorState'

describe('ErrorState', () => {
  it('shows the message as an alert', () => {
    render(<ErrorState message="Something broke" />)
    expect(screen.getByRole('alert')).toHaveTextContent('Something broke')
  })

  it('calls onRetry when Retry is clicked', () => {
    const onRetry = vi.fn()
    render(<ErrorState message="x" onRetry={onRetry} />)
    fireEvent.click(screen.getByRole('button', { name: 'Retry' }))
    expect(onRetry).toHaveBeenCalledTimes(1)
  })

  it('shows no Retry button when none is provided', () => {
    render(<ErrorState message="x" />)
    expect(screen.queryByRole('button')).toBeNull()
  })
})