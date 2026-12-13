import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const linkClass = ({ isActive }) =>
  `rounded-full px-3 py-1.5 text-sm font-medium transition ${isActive ? 'bg-ink text-paper' : 'text-ink/70 hover:text-ink'}`

export default function Navbar() {
  const { user, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="sticky top-0 z-30 border-b border-ink/10 bg-paper/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <NavLink to="/" className="flex items-center gap-2 font-display text-xl font-bold">
          <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-white">✦</span>
          Showtime
        </NavLink>
        {user && (
          <nav className="flex flex-wrap items-center gap-1">
            <NavLink to="/" end className={linkClass}>Events</NavLink>
            <NavLink to="/bookings" className={linkClass}>My Bookings</NavLink>
            {isAdmin && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}
            <span className="ml-2 hidden text-sm text-stone-500 sm:inline">Hi, {user.name.split(' ')[0]}</span>
            <button
              onClick={() => { logout(); navigate('/login') }}
              className="ml-1 rounded-full px-3 py-1.5 text-sm font-medium text-stone-500 hover:text-brand"
            >
              Log out
            </button>
          </nav>
        )}
      </div>
    </header>
  )
}
