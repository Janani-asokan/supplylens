import { Eye, EyeOff, LockKeyhole } from 'lucide-react'
import { FormEvent, useState } from 'react'
import { api, ApiError } from '../api/client'
import { endReviewerSession, startReviewerSession } from '../auth'

export function LoginPage({ onAuthenticated }: { onAuthenticated: () => void }) {
  const [username, setUsername] = useState('reviewer')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setSubmitting(true)
    setError('')
    startReviewerSession(username.trim(), password)
    try {
      await api.dashboard()
      onAuthenticated()
    } catch (reason) {
      endReviewerSession()
      setError(reason instanceof ApiError && reason.status === 401
        ? 'The username or password is incorrect.'
        : reason instanceof Error ? reason.message : 'Sign-in failed. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return <main className="login-main"><section className="login-card" aria-labelledby="login-title"><div className="login-emblem"><LockKeyhole size={24} /></div><div className="eyebrow">Protected demonstration</div><h1 id="login-title">Welcome to SupplyLens</h1><p>Enter the reviewer credentials supplied with this demonstration. They remain only in this browser tab.</p><form onSubmit={submit}><label>Username<input autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} required /></label><label>Password<div className="password-field"><input type={showPassword ? 'text' : 'password'} autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required /><button type="button" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <EyeOff size={17} /> : <Eye size={17} />}</button></div></label>{error ? <p className="login-error" role="alert">{error}</p> : null}<button className="primary-button" disabled={submitting}>{submitting ? 'Verifying…' : 'Open workspace'}</button></form></section></main>
}
