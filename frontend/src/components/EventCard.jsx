import { bookingState, formatDateTime, formatPrice } from '../lib/rules'
import { Button, CategoryChip } from './ui'

/** An event shown as a ticket: details on the left, price and action on the stub. */
export default function EventCard({ event, onBook, adminActions }) {
  const { bookable, reason } = bookingState(event)
  const fewLeft = event.seats_available > 0 && event.seats_available <= 10

  return (
    <article className="group flex flex-col overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-ink/10 transition hover:-translate-y-0.5 hover:shadow-md sm:flex-row">
      <div className="flex-1 p-5">
        <div className="flex items-center justify-between gap-2">
          <CategoryChip category={event.category} />
          <span className="font-mono text-[11px] text-stone-400">{event.code}</span>
        </div>
        <h3 className="mt-3 font-display text-lg font-bold leading-snug">{event.name}</h3>
        <p className="mt-1 text-sm text-stone-600">📍 {event.venue}</p>
        <p className="mt-0.5 text-sm text-stone-600">🗓 {formatDateTime(event.starts_at)}</p>
        {adminActions && <div className="mt-4 flex flex-wrap gap-2">{adminActions}</div>}
      </div>

      <div className="relative flex items-center justify-between gap-3 border-t-2 border-dashed border-stone-200 bg-paper/60 p-5 sm:w-44 sm:flex-col sm:items-stretch sm:justify-center sm:border-l-2 sm:border-t-0">
        <div className="sm:text-center">
          <p className="font-display text-2xl font-bold">{formatPrice(event.price)}</p>
          <p className={`text-xs font-medium ${event.seats_available === 0 ? 'text-red-600' : fewLeft ? 'text-amber-600' : 'text-stone-500'}`}>
            {event.seats_available === 0 ? 'No seats left' : `${event.seats_available} seat${event.seats_available === 1 ? '' : 's'} left`}
          </p>
        </div>
        {onBook && (
          <Button onClick={() => onBook(event)} disabled={!bookable} title={reason ?? 'Book tickets'}>
            {bookable ? 'Book' : reason}
          </Button>
        )}
      </div>
    </article>
  )
}
