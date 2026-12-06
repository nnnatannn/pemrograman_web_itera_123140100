import { useCallback, useState } from 'react';
import { Link } from 'react-router-dom';
import { request } from '../api/libraryApi';
import DeleteButton from '../components/DeleteButton';
import Status from '../components/Status';
import useLoad from '../components/useLoad';

export default function ListPage({ resource }) {
  const [query, setQuery] = useState('');
  const [removeError, setRemoveError] = useState('');
  const load = useCallback((signal) => request(resource.endpoint, { signal }), [resource]);
  const data = useLoad(resource.endpoint, load);
  const matching = (data.data ?? []).filter((record) => (
    resource.columns.some(({ key, display }) => (
      String(display ? display(record) : record[key] ?? '').toLowerCase().includes(query.trim().toLowerCase())
    ))
  ));

  return (
    <>
      <header className="page-heading">
        <div>
          <h1>{resource.plural}</h1>
          <p>{resource.description}</p>
        </div>
        <Link className="button button-primary" to={`${resource.path}/tambah`}>+ Tambah {resource.label}</Link>
      </header>
      <Status {...data} />
      {removeError && <div className="error-box mb-4" role="alert">{removeError}</div>}
      {data.data && (
        <section className="panel">
          <div className="toolbar">
            <label className="search">
              <span className="sr-only">Cari {resource.label}</span>
              <input type="search" placeholder={`Cari ${resource.label}…`} value={query} onChange={(event) => setQuery(event.target.value)} />
            </label>
            <span className="text-sm text-slate-600">{matching.length} {resource.label}</span>
          </div>
          {matching.length ? (
            <div className="overflow-x-auto">
              <table>
                <caption className="sr-only">{resource.plural}</caption>
                <thead>
                  <tr>
                    {resource.columns.map((column) => <th scope="col" key={column.key}>{column.label}</th>)}
                    <th scope="col">Aksi</th>
                  </tr>
                </thead>
                <tbody>
                  {matching.map((record) => (
                    <tr key={record.id}>
                      {resource.columns.map((column) => (
                        <td key={column.key} className={column.key === 'code' ? 'font-mono text-sm' : undefined}>
                          {column.key === resource.titleKey ? (
                            <Link className="record-link" to={`${resource.path}/${record.id}`}>{record[column.key]}</Link>
                          ) : (
                            (column.display ? column.display(record) : record[column.key]) || '—'
                          )}
                        </td>
                      ))}
                      <td>
                        <div className="flex gap-2">
                          <Link className="button button-secondary" to={`${resource.path}/${record.id}/ubah`}>Ubah</Link>
                          <DeleteButton resource={resource} record={record} onDelete={data.reload} onError={setRemoveError} />
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="p-8 text-center text-slate-600">
              {query.trim() ? 'Pencarian tidak menemukan hasil.' : `Belum ada ${resource.label}.`}
            </p>
          )}
        </section>
      )}
    </>
  );
}
