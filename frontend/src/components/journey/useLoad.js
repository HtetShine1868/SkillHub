import { useCallback, useEffect, useState } from 'react'
import { errorMessage } from '../../utils/labels'

/** Runs an async loader when `key` changes and offers a retry. */
export default function useLoad(loader, key, failureText) {
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState({ request: null, data: null, error: null })
  const request = `${key}:${attempt}`

  useEffect(() => {
    let cancelled = false
    loader()
      .then((data) => !cancelled && setResult({ request, data, error: null }))
      .catch((err) => !cancelled && setResult({ request, data: null, error: errorMessage(err, failureText) }))
    return () => {
      cancelled = true
    }
    // The loader is recreated on every render; `request` identifies what to load.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [request])

  const retry = useCallback(() => setAttempt((n) => n + 1), [])
  const fresh = result.request === request

  return {
    data: fresh ? result.data : null,
    error: fresh ? result.error : null,
    loading: !fresh,
    retry,
  }
}
