import { useEffect, useState } from 'react'
import { FiAlertCircle, FiBarChart2, FiLoader } from 'react-icons/fi'
import {
  getFeatureImportance,
  type FeatureImportanceResponse,
} from '../services/featureImportanceApi'

function isAbortError(reason: unknown): boolean {
  return reason instanceof DOMException && reason.name === 'AbortError'
}

export default function FeatureImportanceChart() {
  const [data, setData] = useState<FeatureImportanceResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setError('')

    getFeatureImportance(controller.signal)
      .then(setData)
      .catch((reason: unknown) => {
        if (isAbortError(reason)) return
        setError(reason instanceof Error
          ? reason.message
          : 'No fue posible cargar la importancia de las variables.')
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [reloadKey])

  return (
    <section className="feature-importance" aria-labelledby="feature-importance-title">
      <header className="feature-importance-heading">
        <div>
          <p className="eyebrow">Lectura del modelo predictivo</p>
          <h2 id="feature-importance-title">Qué variables pesan más</h2>
          <p>
            Ranking de las características que más contribuyen a las predicciones
            del modelo Saber Pro.
          </p>
        </div>
        {data && (
          <span className="feature-importance-count">
            {data.ranking.length} de {data.total_features} variables
          </span>
        )}
      </header>

      {loading ? (
        <div className="feature-importance-message" role="status">
          <FiLoader className="export-spinner" aria-hidden="true" />
          <span>Cargando importancia del modelo...</span>
        </div>
      ) : error ? (
        <div className="feature-importance-message is-error" role="alert">
          <FiAlertCircle aria-hidden="true" />
          <div>
            <p>{error}</p>
            <button type="button" onClick={() => setReloadKey((key) => key + 1)}>
              Reintentar
            </button>
          </div>
        </div>
      ) : data ? (
        <>
          <div className="feature-importance-top">
            <FiBarChart2 aria-hidden="true" />
            <div>
              <span>Variable de mayor peso</span>
              <strong>{data.top_variable}</strong>
            </div>
            <b>{(data.top_importancia * 100).toLocaleString('es-CO', { maximumFractionDigits: 1 })}%</b>
          </div>

          <ol className="feature-importance-list" aria-label="Variables ordenadas por importancia">
            {data.ranking.map(({ variable, importancia }, index) => {
              const percentage = Math.min(100, Math.max(0, importancia * 100))
              return (
                <li className="feature-importance-row" key={`${variable}-${index}`}>
                  <div className="feature-importance-label">
                    <span>{variable}</span>
                    <strong>{percentage.toLocaleString('es-CO', { maximumFractionDigits: 1 })}%</strong>
                  </div>
                  <div
                    className="feature-importance-track"
                    role="img"
                    aria-label={`${variable}: ${percentage.toLocaleString('es-CO', { maximumFractionDigits: 1 })}%`}
                  >
                    <span style={{ width: `${percentage}%` }} />
                  </div>
                </li>
              )
            })}
          </ol>

          <p className="feature-importance-note">
            La importancia indica el peso relativo usado por el modelo; no demuestra
            que una variable cause un cambio en el puntaje.
          </p>
        </>
      ) : null}
    </section>
  )
}
