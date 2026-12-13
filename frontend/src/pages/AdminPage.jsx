import { useEffect, useState } from 'react'
import EventCard from '../components/EventCard'
import EventForm from '../components/EventForm'
import { Button, EmptyState, Field, Modal, inputClass } from '../components/ui'
import { useToast } from '../context/ToastContext'
import { api } from '../lib/api'

export default function AdminPage() {
  const notify = useToast()
  const [events, setEvents] = useState([])
  const [editing, setEditing] = useState(null) // null = closed, {} = new, event = edit
  const [seatsFor, setSeatsFor] = useState(null)

  const load = () => api.listEvents().then(setEvents).catch((err) => notify(err.message, 'error'))
  useEffect(() => { load() }, [])

  async function save(data) {
    if (editing?.id) await api.updateEvent(editing.id, data)
    else await api.createEvent(data)
    notify(editing?.id ? 'Event updated' : 'Event created')
    setEditing(null)
    load()
  }

  async function remove(event) {
    if (!window.confirm(`Delete "${event.name}"? Its bookings will be removed too.`)) return
    try {
      await api.deleteEvent(event.id)
      notify('Event deleted')
      load()
    } catch (err) {
      notify(err.message, 'error')
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="font-display text-sm font-bold uppercase tracking-[0.3em] text-brand">Admin</p>
          <h1 className="font-display text-4xl font-bold">Manage events</h1>
        </div>
        <Button onClick={() => setEditing({})}>+ New event</Button>
      </div>

      {events.length === 0 ? (
        <EmptyState title="No upcoming events">Create the first one.</EmptyState>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              adminActions={
                <>
                  <Button variant="ghost" onClick={() => setEditing(event)}>Edit</Button>
                  <Button variant="ghost" onClick={() => setSeatsFor(event)}>Add seats</Button>
                  <Button variant="danger" onClick={() => remove(event)}>Delete</Button>
                </>
              }
            />
          ))}
        </div>
      )}

      {editing && (
        <Modal title={editing.id ? `Edit · ${editing.name}` : 'New event'} onClose={() => setEditing(null)}>
          <EventForm initial={editing.id ? editing : null} onSubmit={save} onCancel={() => setEditing(null)} />
        </Modal>
      )}
      {seatsFor && (
        <AddSeatsModal
          event={seatsFor}
          onClose={() => setSeatsFor(null)}
          onDone={(updated) => {
            setSeatsFor(null)
            notify(`${updated.name} now has ${updated.seats_available} seats`)
            load()
          }}
        />
      )}
    </div>
  )
}

function AddSeatsModal({ event, onClose, onDone }) {
  const [seats, setSeats] = useState(10)
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    try {
      onDone(await api.addSeats(event.id, seats))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <Modal title={`Add seats · ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <Field label="Seats to add" hint={`Currently ${event.seats_available} available`}>
          <input className={inputClass} type="number" min="1" step="1" value={seats} onChange={(e) => setSeats(e.target.valueAsNumber)} required />
        </Field>
        {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <Button type="submit" className="w-full">Add seats</Button>
      </form>
    </Modal>
  )
}
