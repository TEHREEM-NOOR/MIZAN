import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import BackendStatus from './BackendStatus'
import { getHealth } from '../services/health'

vi.mock('../services/health', () => ({ getHealth: vi.fn() }))

describe('BackendStatus', () => {
  it('shows a healthy backend and database', async () => {
    vi.mocked(getHealth).mockResolvedValue({
      status: 'healthy',
      application: 'MIZAN',
      version: '0.1.0',
      database: 'ok',
    })
    render(<BackendStatus />)
    expect(await screen.findByText('healthy')).toBeInTheDocument()
    expect(screen.getByText('ok')).toBeInTheDocument()
  })

  it('shows a degraded backend when the database is unavailable', async () => {
    vi.mocked(getHealth).mockResolvedValue({
      status: 'degraded',
      application: 'MIZAN',
      version: '0.1.0',
      database: 'unavailable',
    })
    render(<BackendStatus />)
    expect(await screen.findByText('degraded')).toBeInTheDocument()
    expect(screen.getByText('unavailable')).toBeInTheDocument()
  })

  it('shows an error with Retry when the backend is unreachable', async () => {
    vi.mocked(getHealth).mockRejectedValue(new Error('Cannot reach the MIZAN backend.'))
    render(<BackendStatus />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Cannot reach')
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument()
  })
})