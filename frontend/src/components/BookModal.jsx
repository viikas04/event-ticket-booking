import { useState } from 'react'
import { api } from '../lib/api'
import { formatDateTime, formatPrice } from '../lib/rules'
import { Button, Field, Modal, inputClass } from './ui'

export default function BookModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const max = event.seats_available
  const valid = Number.isInteger(tickets) && tickets >= 1 && tickets <= max

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const booking = await api.book(event.id, tickets)
      onBooked(booking)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <Modal title={`Book · ${event.name}`} onClose={onClose}>
      <p className="mb-4 text-sm text-stone-600">{event.venue} · {formatDateTime(event.starts_at)}</p>
      <form onSubmit={submit} className="space-y-4">
        <Field label="Number of tickets" hint={`${max} seat(s) available`}>
          <div className="flex items-center gap-2">
            <Button type="button" variant="ghost" onClick={() => setTickets((t) => Math.max(1, t - 1))} aria-label="Fewer">−</Button>
            <input
              type="number"
              min={1}
              max={max}
              step={1}
              value={Number.isNaN(tickets) ? '' : tickets}
              onChange={(e) => setTickets(e.target.valueAsNumber)}
              className={`${inputClass} w-24 text-center`}
              aria-label="Number of tickets"
            />
            <Button type="button" variant="ghost" onClick={() => setTickets((t) => Math.min(max, (t || 0) + 1))} aria-label="More">+</Button>
          </div>
        </Field>
        <div className="flex items-center justify-between rounded-xl bg-white p-4 ring-1 ring-ink/10">
          <span className="text-sm text-stone-600">Total</span>
          <span className="font-display text-2xl font-bold">{valid ? formatPrice(event.price * tickets) : '—'}</span>
        </div>
        {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <Button type="submit" className="w-full" disabled={!valid || busy}>
          {busy ? 'Booking…' : `Confirm ${valid ? tickets : ''} ticket${tickets === 1 ? '' : 's'}`}
        </Button>
      </form>
    </Modal>
  )
}
