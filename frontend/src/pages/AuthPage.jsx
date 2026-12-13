import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button, Field, inputClass } from '../components/ui'
import { useAuth } from '../context/AuthContext'

export default function AuthPage({ mode }) {
  const isRegister = mode === 'register'
  const { login, register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      if (isRegister) await register(form.name, form.email, form.password)
      else await login(form.email, form.password)
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto grid min-h-[calc(100vh-64px)] max-w-6xl items-center gap-10 px-4 py-10 md:grid-cols-2">
      <section className="hidden md:block">
        <p className="font-display text-sm font-bold uppercase tracking-[0.3em] text-brand">Live · Loud · Local</p>
        <h1 className="mt-4 font-display text-6xl font-bold leading-[0.95]">
          Your next<br />great night<br />starts <span className="text-brand">here.</span>
        </h1>
        <p className="mt-6 max-w-md text-stone-600">Concerts, conferences, matches and shows — find an event, pick your seats and you're in.</p>
      </section>

      <form onSubmit={submit} className="mx-auto w-full max-w-md space-y-4 rounded-3xl bg-white p-8 shadow-xl ring-1 ring-ink/10">
        <h2 className="font-display text-2xl font-bold">{isRegister ? 'Create your account' : 'Welcome back'}</h2>
        {isRegister && (
          <Field label="Name">
            <input className={inputClass} value={form.name} onChange={set('name')} required autoComplete="name" />
          </Field>
        )}
        <Field label="Email">
          <input className={inputClass} type="email" value={form.email} onChange={set('email')} required autoComplete="email" />
        </Field>
        <Field label="Password" hint={isRegister ? 'At least 6 characters' : undefined}>
          <input
            className={inputClass}
            type="password"
            minLength={isRegister ? 6 : undefined}
            value={form.password}
            onChange={set('password')}
            required
            autoComplete={isRegister ? 'new-password' : 'current-password'}
          />
        </Field>
        {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <Button type="submit" className="w-full py-2.5" disabled={busy}>
          {busy ? 'Please wait…' : isRegister ? 'Sign up' : 'Log in'}
        </Button>
        <p className="text-center text-sm text-stone-600">
          {isRegister ? 'Already have an account? ' : 'New here? '}
          <Link to={isRegister ? '/login' : '/register'} className="font-semibold text-brand hover:underline">
            {isRegister ? 'Log in' : 'Create an account'}
          </Link>
        </p>
      </form>
    </div>
  )
}
