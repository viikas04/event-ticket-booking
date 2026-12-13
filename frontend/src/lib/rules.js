// Pure UI rules, kept free of React so they are easy to test.

/** The API stores times as naive UTC ("2027-01-20T14:00:00"); read them as UTC. */
export function parseApiDate(value) {
  if (!value) return null
  return new Date(/[zZ]|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`)
}

/** Whether the Book button should be enabled, and why not if it isn't. */
export function bookingState(event, now = new Date()) {
  if (parseApiDate(event.starts_at) <= now) return { bookable: false, reason: 'Already started' }
  if (event.seats_available <= 0) return { bookable: false, reason: 'Sold out' }
  return { bookable: true, reason: null }
}

/** A booking can be cancelled while it is confirmed and its event hasn't started. */
export function canCancel(booking, now = new Date()) {
  return booking.status === 'confirmed' && parseApiDate(booking.event.starts_at) > now
}

const rupees = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 })

export function formatPrice(amount) {
  return amount === 0 ? 'Free' : `₹${rupees.format(amount)}`
}

export function formatDateTime(value) {
  return parseApiDate(value).toLocaleString('en-IN', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit',
  })
}

/** Convert a value from <input type="datetime-local"> (local time) to an ISO string in UTC. */
export function localInputToIso(value) {
  return new Date(value).toISOString()
}

/** Convert an API timestamp to the "YYYY-MM-DDTHH:mm" local format a datetime-local input expects. */
export function apiToLocalInput(value) {
  const d = parseApiDate(value)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}
