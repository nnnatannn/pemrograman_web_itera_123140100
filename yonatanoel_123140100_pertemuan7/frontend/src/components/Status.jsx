export default function Status({ loading, error, reload }) {
  if (loading) return <p className="panel p-6" role="status">Memuat data…</p>;
  if (!error) return null;
  return (
    <div className="error-box" role="alert">
      <p>{error}</p>
      {reload && <button type="button" className="button button-secondary mt-3" onClick={reload}>Coba lagi</button>}
    </div>
  );
}
