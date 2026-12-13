import { useCallback, useEffect, useState } from 'react'
import BookModal from '../components/BookModal'
import EventCard from '../components/EventCard'
import { Button, CATEGORIES, EmptyState, Field, inputClass } from '../components/ui'
import { useToast } from '../context/ToastContext'
import { api } from '../lib/api'
import { localInputToIso } from '../lib/rules'

const EMPTY_FILTERS = { name: '', venue: '', category: '', date_from: '', date_to: '', min_price: '', max_price: '' }

export default function EventsPage() {
  const notify = useToast()
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [booking, setBooking] = useState(null)
  const set = (key) => (e) => setFilters({ ...filters, [key]: e.target.value })

  const load = useCallback(async (f = EMPTY_FILTERS) => {
    setLoading(true)
    setError('')
    try {
      const active = Object.values(f).some(Boolean)
      const params = {
        ...f,
        date_from: f.date_from && localInputToIso(`${f.date_from}T00:00`),
        date_to: f.date_to && localInputToIso(`${f.date_to}T23:59`),
      }
      setEvents(active ? await api.searchEvents(params) : await api.listEvents())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])

  function onSearch(e) {
    e.preventDefault()
    load(filters)
  }

  function onReset() {
    setFilters(EMPTY_FILTERS)
    load()
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <div className="mb-6">
        <p className="font-display text-sm font-bold uppercase tracking-[0.3em] text-brand">Upcoming</p>
        <h1 className="font-display text-4xl font-bold">What's on</h1>
      </div>

      <form onSubmit={onSearch} className="mb-8 grid gap-3 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-ink/10 sm:grid-cols-2 lg:grid-cols-4">
        <Field label="Event name"><input className={inputClass} value={filters.name} onChange={set('name')} placeholder="e.g. Summit" /></Field>
        <Field label="Venue / city"><input className={inputClass} value={filters.venue} onChange={set('venue')} placeholder="e.g. Bengaluru" /></Field>
        <Field label="Category">
          <select className={inputClass} value={filters.category} onChange={set('category')}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c[0].toUpperCase() + c.slice(1)}</option>)}
          </select>
        </Field>
        <div className="grid grid-cols-2 gap-2">
          <Field label="Min ₹"><input className={inputClass} type="number" min="0" value={filters.min_price} onChange={set('min_price')} /></Field>
          <Field label="Max ₹"><input className={inputClass} type="number" min="0" value={filters.max_price} onChange={set('max_price')} /></Field>
        </div>
        <Field label="From date"><input className={inputClass} type="date" value={filters.date_from} onChange={set('date_from')} /></Field>
        <Field label="To date"><input className={inputClass} type="date" value={filters.date_to} onChange={set('date_to')} /></Field>
        <div className="flex items-end gap-2 sm:col-span-2">
          <Button type="submit" variant="dark">Search</Button>
          <Button type="button" variant="ghost" onClick={onReset}>Clear</Button>
        </div>
      </form>

      {error && <p className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {loading ? (
        <p className="text-stone-500">Loading events…</p>
      ) : events.length === 0 ? (
        <EmptyState title="No events found">Try clearing a filter or check back soon.</EmptyState>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {events.map((event) => <EventCard key={event.id} event={event} onBook={setBooking} />)}
        </div>
      )}

      {booking && (
        <BookModal
          event={booking}
          onClose={() => setBooking(null)}
          onBooked={(b) => {
            setBooking(null)
            notify(`Booked ${b.tickets} ticket(s) for ${b.event.name}`)
            load(filters)
          }}
        />
      )}
    </div>
  )
}
