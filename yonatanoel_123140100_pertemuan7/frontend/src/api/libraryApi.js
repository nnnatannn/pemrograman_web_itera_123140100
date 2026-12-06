const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:6543/api/v1').replace(/\/$/, '');

export async function request(resource, { id, method = 'GET', data, signal } = {}) {
  const path = id === undefined ? resource : `${resource}/${encodeURIComponent(id)}`;
  let response;
  try {
    response = await fetch(`${API_URL}/${path}`, {
      method,
      signal,
      ...(data && {
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      }),
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Server API tidak dapat dijangkau. Pastikan Pyramid sedang berjalan.');
  }

  if (response.status === 204) return null;
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    const message = Object.values(result?.errors ?? {}).flat().join(' ');
    throw Object.assign(new Error(message || `Permintaan gagal (HTTP ${response.status}).`), {
      fields: result?.errors ?? {},
    });
  }
  return result;
}
