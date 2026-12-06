import { useEffect, useState } from 'react';

export default function useLoad(key, load) {
  const [result, setResult] = useState(null);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal).then(
      (data) => {
        if (!controller.signal.aborted) setResult({ key, attempt, data });
      },
      (error) => {
        if (!controller.signal.aborted) setResult({ key, attempt, error: error.message });
      },
    );
    return () => controller.abort();
  }, [key, load, attempt]);

  const current = result?.key === key && result.attempt === attempt ? result : {};
  return {
    ...current,
    loading: !current.data && !current.error,
    reload: () => setAttempt((value) => value + 1),
  };
}
