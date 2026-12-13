import { createContext, useContext, useState } from 'react'
import { api, tokenStore } from '../lib/api'

const AuthContext = createContext(null)
const USER_KEY = 'showtime.user'

function loadUser() {
  try { return JSON.parse(localStorage.getItem(USER_KEY)) } catch { return null }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => (tokenStore.get() ? loadUser() : null))

  async function login(email, password) {
    const { access_token, user } = await api.login({ email, password })
    tokenStore.set(access_token)
    try { localStorage.setItem(USER_KEY, JSON.stringify(user)) } catch { /* ignore */ }
    setUser(user)
    return user
  }

  async function register(name, email, password) {
    await api.register({ name, email, password })
    return login(email, password)
  }

  function logout() {
    tokenStore.set(null)
    try { localStorage.removeItem(USER_KEY) } catch { /* ignore */ }
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, isAdmin: user?.role === 'admin', login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
