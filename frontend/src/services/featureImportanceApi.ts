import { authHeaders } from './authApi'

const API_ORIGIN = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '')

export interface FeatureImportance {
  variable: string
  importancia: number
}

export interface FeatureImportanceResponse {
  top_variable: string
  top_importancia: number
  ranking: FeatureImportance[]
  total_features: number
}

export async function getFeatureImportance(
  signal?: AbortSignal,
): Promise<FeatureImportanceResponse> {
  let response: Response
  try {
    response = await fetch(`${API_ORIGIN}/api/modelo/importancia`, {
      headers: authHeaders(),
      signal,
    })
  } catch (reason) {
    if (reason instanceof DOMException && reason.name === 'AbortError') throw reason
    throw new Error('No fue posible conectarse con la API.')
  }

  if (!response.ok) {
    let message = `La API respondió con el estado ${response.status}.`
    try {
      const body = await response.json() as { detail?: unknown }
      if (typeof body.detail === 'string') message = body.detail
    } catch {
      // Retain the HTTP status when the API does not provide JSON details.
    }
    throw new Error(message)
  }

  return response.json() as Promise<FeatureImportanceResponse>
}
