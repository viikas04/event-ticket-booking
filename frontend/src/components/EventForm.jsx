import { useState } from 'react'
import { apiToLocalInput, localInputToIso } from '../lib/rules'
import { Button, CATEGORIES, Field, inputClass } from './ui'

const BLANK = { code: '', name: '', venue: '', category: 'concert', starts_at: '', price: '', seats_available: '' }

/** Create or edit an event. `initial` is an existing event when editing. */
export default function EventForm({ initial, onSubmit, onCancel }) {
  const [form, setForm] = useState(() =>
    initial ? { ...initial, starts_at: apiToLocalInput(initial.starts_at) } : BLANK,
  )
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      await onSubmit({
        code: form.code,
        name: form.name,
        venue: form.venue,
        category: form.category,
        starts_at: localInputToIso(form.starts_at),
        price: Number(form.price),
        seats_available: Number(form.seats_available),
      })
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
      <Field label="Event code"><input className={inputClass} value={form.code} onChange={set('code')} required placeholder="EVT-2027-01" /></Field>
      <Field label="Category">
        <select className={inputClass} value={form.category} onChange={set('category')}>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c[0].toUpperCase() + c.slice(1)}</option>)}
        </select>
      </Field>
      <div className="sm:col-span-2"><Field label="Name"><input className={inputClass} value={form.name} onChange={set('name')} required /></Field></div>
      <div className="sm:col-span-2"><Field label="Venue"><input className={inputClass} value={form.venue} onChange={set('venue')} required /></Field></div>
      <Field label="Date & time"><input className={inputClass} type="datetime-local" value={form.starts_at} onChange={set('starts_at')} required /></Field>
      <Field label="Ticket price (₹)"><input className={inputClass} type="number" min="0" step="0.01" value={form.price} onChange={set('price')} required /></Field>
      <Field label="Seats available"><input className={inputClass} type="number" min="0" step="1" value={form.seats_available} onChange={set('seats_available')} required /></Field>
      {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700 sm:col-span-2">{error}</p>}
      <div className="flex justify-end gap-2 sm:col-span-2">
        <Button type="button" variant="ghost" onClick={onCancel}>Cancel</Button>
        <Button type="submit" disabled={busy}>{busy ? 'Saving…' : initial ? 'Save changes' : 'Create event'}</Button>
      </div>
    </form>
  )
}
