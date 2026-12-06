import { useState } from 'react';
import { request } from '../api/libraryApi';

export default function DeleteButton({ resource, record, onDelete, onError }) {
  const [busy, setBusy] = useState(false);

  async function handleDelete() {
    if (!window.confirm(`Hapus ${resource.label} “${record[resource.titleKey]}”?`)) return;
    setBusy(true);
    onError('');
    try {
      await request(resource.endpoint, { id: record.id, method: 'DELETE' });
      onDelete();
    } catch (error) {
      onError(error.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <button className="button button-danger" type="button" onClick={handleDelete} disabled={busy}>
      {busy ? 'Menghapus…' : 'Hapus'}
    </button>
  );
}
