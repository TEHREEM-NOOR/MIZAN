import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import RegistryBadge from './RegistryBadge'

describe('RegistryBadge', () => {
  it('turns snake_case statuses into readable labels', () => {
    render(<RegistryBadge status="not_started" />)
    expect(screen.getByText('Not started')).toBeInTheDocument()
  })
})