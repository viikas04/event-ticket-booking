import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import EventCard from './EventCard'

const base = {
  id: 1, code: 'EVT-1', name: 'Rock Night', venue: 'Mysuru', category: 'concert',
  starts_at: '2099-01-01T18:00:00', price: 500, seats_available: 20,
}

describe('EventCard', () => {
  it('enables Book for an upcoming event with seats', () => {
    const onBook = vi.fn()
    render(<EventCard event={base} onBook={onBook} />)
    screen.getByRole('button', { name: 'Book' }).click()
    expect(onBook).toHaveBeenCalledWith(base)
  })

  it('disables Book when sold out', () => {
    render(<EventCard event={{ ...base, seats_available: 0 }} onBook={() => {}} />)
    expect(screen.getByRole('button', { name: 'Sold out' })).toBeDisabled()
  })

  it('disables Book once the event has started', () => {
    render(<EventCard event={{ ...base, starts_at: '2000-01-01T00:00:00' }} onBook={() => {}} />)
    expect(screen.getByRole('button', { name: 'Already started' })).toBeDisabled()
  })
})
