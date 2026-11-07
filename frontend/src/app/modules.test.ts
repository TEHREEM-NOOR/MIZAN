import { describe, expect, it } from 'vitest'
import { MODULES } from './modules'

describe('module list', () => {
  it('contains the eleven planned modules with unique ids', () => {
    expect(MODULES).toHaveLength(11)
    expect(new Set(MODULES.map((m) => m.id)).size).toBe(11)
  })

  it('claims no module is implemented yet', () => {
    // Update this test deliberately when a module genuinely ships.
    for (const module of MODULES) {
      expect(module.status).not.toBe('implemented')
    }
  })
})