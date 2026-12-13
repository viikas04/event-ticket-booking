import { describe, expect, it } from 'vitest'
import { bookingState, canCancel, formatPrice, parseApiDate } from './rules'

const NOW = new Date('2027-01-10T10:00:00Z')
const event = (overrides = {}) => ({ starts_at: '2027-01-20T14:00:00', seats_available: 5, ...overrides })

describe('parseApiDate', () => {
  it('treats API timestamps (naive UTC) as UTC', () => {
    expect(parseApiDate('2027-01-20T14:00:00').toISOString()).toBe('2027-01-20T14:00:00.000Z')
  })
})

describe('bookingState', () => {
  it('is bookable when the event is upcoming and has seats', () => {
    expect(bookingState(event(), NOW)).toEqual({ bookable: true, reason: null })
  })
  it('is sold out when no seats are left', () => {
    expect(bookingState(event({ seats_available: 0 }), NOW)).toEqual({ bookable: false, reason: 'Sold out' })
  })
  it('is closed once the event has started', () => {
    expect(bookingState(event({ starts_at: '2027-01-10T09:59:00' }), NOW)).toEqual({ bookable: false, reason: 'Already started' })
  })
})

describe('canCancel', () => {
  it('allows cancelling a confirmed booking before the event', () => {
    expect(canCancel({ status: 'confirmed', event: event() }, NOW)).toBe(true)
  })
  it('does not allow cancelling twice', () => {
    expect(canCancel({ status: 'cancelled', event: event() }, NOW)).toBe(false)
  })
  it('does not allow cancelling after the event started', () => {
    expect(canCancel({ status: 'confirmed', event: event({ starts_at: '2027-01-01T00:00:00' }) }, NOW)).toBe(false)
  })
})

describe('formatPrice', () => {
  it('formats rupees in Indian style', () => {
    expect(formatPrice(125000)).toBe('₹1,25,000')
    expect(formatPrice(0)).toBe('Free')
  })
})
