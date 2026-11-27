import { authHeaders } from './authApi'

const API_ORIGIN = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '')

export interface ProjectedGlobalScore {
  periodo_actual: string
  periodo_proyectado: string
  puntaje_estimado: number
  intervalo_confianza: {
    nivel: number
    limite_inferior: number
    limite_superior: number
  }
  metodo: string
  periodos_analizados: number
  serie_historica: Array<{ periodo: string; promedio: number }>
  serie_proyectada: Array<{
    periodo: string
    puntaje_estimado: number
    limite_inferior: number
    limite_superior: number
  }>
}

export async function getProjectedGlobalScore(
  signal?: AbortSignal,
): Promise<ProjectedGlobalScore> {
  let response: Response
  try {
    response = await fetch(`${API_ORIGIN}/api/proyeccion/puntaje-global`, {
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

  return response.json() as Promise<ProjectedGlobalScore>
}
