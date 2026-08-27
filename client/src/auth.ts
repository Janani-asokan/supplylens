const AUTH_STORAGE_KEY = 'supplylens.reviewer-auth.v1'

export function getAuthorizationHeader(): string | null {
  return sessionStorage.getItem(AUTH_STORAGE_KEY)
}

export function hasReviewerSession(): boolean {
  return Boolean(getAuthorizationHeader())
}

export function startReviewerSession(username: string, password: string): void {
  const bytes = new TextEncoder().encode(`${username}:${password}`)
  const encoded = btoa(Array.from(bytes, (byte) => String.fromCharCode(byte)).join(''))
  sessionStorage.setItem(AUTH_STORAGE_KEY, `Basic ${encoded}`)
}

export function endReviewerSession(): void {
  sessionStorage.removeItem(AUTH_STORAGE_KEY)
}
