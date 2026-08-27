import type { Alternative, Dashboard, Impact, NetworkOverview, ScenarioResult, ScenarioSupplier } from '../types'
import { getAuthorizationHeader } from '../auth'

const API_URL = (import.meta.env.VITE_API_URL as string | undefined) ?? 'http://localhost:8000/api/v1'

export class ApiError extends Error {
  constructor(message: string, public status?: number) { super(message) }
}

async function request<T>(path: string, signal?: AbortSignal): Promise<T> {
  try {
    const authorization = getAuthorizationHeader()
    const headers: HeadersInit = { Accept: 'application/json' }
    if (authorization) headers.Authorization = authorization
    const response = await fetch(`${API_URL}${path}`, { signal, headers })
    if (!response.ok) {
      const body = await response.json().catch(() => null) as { message?: string } | null
      const fallback = response.status === 401
        ? 'Your reviewer session is missing or expired. Please sign in again.'
        : 'We could not load this data. Please try again.'
      throw new ApiError(body?.message ?? fallback, response.status)
    }
    return response.json() as Promise<T>
  } catch (error) {
    if (error instanceof ApiError || (error instanceof DOMException && error.name === 'AbortError')) throw error
    throw new ApiError('SupplyLens cannot reach the data service. Check the connection and try again.')
  }
}

export const api = {
  dashboard: (signal?: AbortSignal) => request<Dashboard>('/dashboard', signal),
  impact: (productId: string, signal?: AbortSignal) => request<Impact>(`/products/${encodeURIComponent(productId)}/impact`, signal),
  alternatives: (productId: string, signal?: AbortSignal) => request<Alternative[]>(`/products/${encodeURIComponent(productId)}/alternatives`, signal),
  network: (signal?: AbortSignal) => request<NetworkOverview>('/network', signal),
  scenarioSuppliers: (signal?: AbortSignal) => request<ScenarioSupplier[]>('/scenarios/suppliers', signal),
  supplierDisruption: (supplierId: string, minReliability: number, signal?: AbortSignal) => request<ScenarioResult>(`/scenarios/supplier-disruption?supplier_id=${encodeURIComponent(supplierId)}&min_reliability=${minReliability}`, signal),
}
