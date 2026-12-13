import { describe, expect, it } from 'vitest'
import { errorMessage } from './api'

describe('errorMessage', () => {
  it('uses a string detail as is', () => {
    expect(errorMessage({ detail: 'Only 3 seat(s) left' }, 'x')).toBe('Only 3 seat(s) left')
  })
  it('joins FastAPI validation errors', () => {
    const body = { detail: [{ loc: ['body', 'tickets'], msg: 'Input should be greater than or equal to 1' }] }
    expect(errorMessage(body, 'x')).toBe('tickets: Input should be greater than or equal to 1')
  })
  it('falls back when there is no detail', () => {
    expect(errorMessage(null, 'Request failed (500)')).toBe('Request failed (500)')
  })
})
