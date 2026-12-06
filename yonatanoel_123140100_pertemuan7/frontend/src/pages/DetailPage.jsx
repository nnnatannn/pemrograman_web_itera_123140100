import { useCallback, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { request } from '../api/libraryApi';
import DeleteButton from '../components/DeleteButton';
import Status from '../components/Status';
import useLoad from '../components/useLoad';

export default function DetailPage({ resource }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const [removeError, setRemoveError] = useState('');
  const load = useCallback((signal) => request(resource.endpoint, { id, signal }), [id, resource]);
  const data = useLoad(id, load);
  const record = data.data;

  return (
    <>
      <Link className="back-link" to={resource.path}>← {resource.plural}</Link>
      <Status {...data} />
      {record && (
        <>
          <header className="page-heading">
            <h1>{record[resource.titleKey]}</h1>
            <div className="flex flex-wrap gap-2">
              <Link className="button button-secondary" to={`${resource.path}/${record.id}/ubah`}>Ubah</Link>
              <DeleteButton resource={resource} record={record} onDelete={() => navigate(resource.path)} onError={setRemoveError} />
            </div>
          </header>
          {removeError && <div className="error-box mb-4" role="alert">{removeError}</div>}
          <dl className="panel details">
            {resource.columns.map(({ key, label, display }) => (
              <div key={key}>
                <dt>{label}</dt>
                <dd>{(display ? display(record) : record[key]) || '—'}</dd>
              </div>
            ))}
          </dl>
        </>
      )}
    </>
  );
}
