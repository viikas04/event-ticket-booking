import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Button, CategoryChip, EmptyState } from '../components/ui'
import { useToast } from '../context/ToastContext'
import { api } from '../lib/api'
import { canCancel, formatDateTime, formatPrice } from '../lib/rules'

export default function BookingsPage() {
  const notify = useToast()
  const [bookings, setBookings] = useState(null)
  const [error, setError] = useState('')

  const load = () => api.myBookings().then(setBookings).catch((err) => setError(err.message))
  useEffect(() => { load() }, [])

  async function cancel(booking) {
    if (!window.confirm(`Cancel ${booking.tickets} ticket(s) for ${booking.event.name}?`)) return
    try {
      await api.cancelBooking(booking.id)
      notify('Booking cancelled — seats released')
      load()
    } catch (err) {
      notify(err.message, 'error')
    }
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <p className="font-display text-sm font-bold uppercase tracking-[0.3em] text-brand">Your tickets</p>
      <h1 className="mb-6 font-display text-4xl font-bold">My bookings</h1>
      {error && <p className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {bookings === null ? (
        <p className="text-stone-500">Loading…</p>
      ) : bookings.length === 0 ? (
        <EmptyState title="No bookings yet">
          <Link to="/" className="font-semibold text-brand hover:underline">Browse events</Link> and grab some tickets.
        </EmptyState>
      ) : (
        <ul className="space-y-3">
          {bookings.map((b) => (
            <li
              key={b.id}
              className={`flex flex-col gap-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-ink/10 sm:flex-row sm:items-center ${b.status === 'cancelled' ? 'opacity-60' : ''}`}
            >
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <CategoryChip category={b.event.category} />
                  <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider ${b.status === 'confirmed' ? 'bg-emerald-600 text-white' : 'bg-stone-300 text-stone-700'}`}>
                    {b.status}
                  </span>
                </div>
                <h3 className="mt-2 font-display text-lg font-bold">{b.event.name}</h3>
                <p className="text-sm text-stone-600">{b.event.venue} · {formatDateTime(b.event.starts_at)}</p>
                <p className="mt-1 text-xs text-stone-400">Booked {formatDateTime(b.booked_at)} · #{b.id}</p>
              </div>
              <div className="flex items-center gap-4 sm:flex-col sm:items-end">
                <div className="sm:text-right">
                  <p className="font-display text-xl font-bold">{formatPrice(b.total_price)}</p>
                  <p className="text-xs text-stone-500">{b.tickets} ticket{b.tickets === 1 ? '' : 's'}</p>
                </div>
                {canCancel(b) && <Button variant="danger" onClick={() => cancel(b)}>Cancel</Button>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
