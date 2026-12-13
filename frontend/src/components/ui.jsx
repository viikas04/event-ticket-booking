// Small shared building blocks so pages stay readable.

export function Button({ variant = 'primary', className = '', ...props }) {
  const styles = {
    primary: 'bg-brand text-white hover:bg-brand-dark disabled:bg-stone-300 disabled:text-stone-500',
    dark: 'bg-ink text-paper hover:bg-black disabled:bg-stone-300',
    ghost: 'bg-transparent text-ink ring-1 ring-ink/15 hover:bg-ink/5 disabled:text-stone-400',
    danger: 'bg-transparent text-red-600 ring-1 ring-red-200 hover:bg-red-50 disabled:text-stone-400',
  }
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition disabled:cursor-not-allowed ${styles[variant]} ${className}`}
      {...props}
    />
  )
}

export function Field({ label, children, hint }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-semibold uppercase tracking-wide text-stone-500">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-xs text-stone-500">{hint}</span>}
    </label>
  )
}

export const inputClass =
  'w-full rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm outline-none transition focus:border-ink focus:ring-2 focus:ring-brand/30'

export function Modal({ title, onClose, children }) {
  return (
    <div className="fixed inset-0 z-40 flex items-end justify-center bg-ink/50 p-4 sm:items-center" onClick={onClose}>
      <div
        role="dialog"
        aria-label={title}
        className="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-paper p-6 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-4 flex items-start justify-between gap-4">
          <h2 className="font-display text-xl font-bold">{title}</h2>
          <button onClick={onClose} className="text-2xl leading-none text-stone-400 hover:text-ink" aria-label="Close">×</button>
        </div>
        {children}
      </div>
    </div>
  )
}

export const CATEGORY_STYLES = {
  concert: 'bg-fuchsia-100 text-fuchsia-800',
  conference: 'bg-sky-100 text-sky-800',
  sports: 'bg-emerald-100 text-emerald-800',
  theatre: 'bg-amber-100 text-amber-800',
  comedy: 'bg-orange-100 text-orange-800',
  other: 'bg-stone-200 text-stone-700',
}

export const CATEGORIES = Object.keys(CATEGORY_STYLES)

export function CategoryChip({ category }) {
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider ${CATEGORY_STYLES[category] ?? CATEGORY_STYLES.other}`}>
      {category}
    </span>
  )
}

export function EmptyState({ title, children }) {
  return (
    <div className="rounded-2xl border-2 border-dashed border-stone-300 p-10 text-center">
      <p className="font-display text-lg font-bold">{title}</p>
      <div className="mt-1 text-sm text-stone-500">{children}</div>
    </div>
  )
}
