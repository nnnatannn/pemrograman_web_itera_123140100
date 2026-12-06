import { useCallback, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { request } from '../api/libraryApi';
import Status from '../components/Status';
import useLoad from '../components/useLoad';

function Field({ field, categories, value, error, clearError }) {
  const { name, label, type = 'text', optional, ...rules } = field;
  const props = {
    id: name,
    name,
    defaultValue: value ?? '',
    required: !optional,
    'aria-invalid': Boolean(error),
    'aria-describedby': error ? `${name}-error` : undefined,
    onChange: () => clearError(name),
  };

  return (
    <div className="field">
      <label htmlFor={name}>{label}{optional && <span className="font-normal text-slate-500"> (opsional)</span>}</label>
      {type === 'select' ? (
        <select {...props}>
          <option value="">Pilih kategori</option>
          {categories.map((category) => <option value={category.id} key={category.id}>{category.name}</option>)}
        </select>
      ) : type === 'textarea' ? (
        <textarea {...props} {...rules} rows={4} />
      ) : (
        <input type={type} {...props} {...rules} />
      )}
      {error && <p id={`${name}-error`} className="text-sm text-red-800" role="alert">{error.join(' ')}</p>}
    </div>
  );
}

function Editor({ record, resource, categories }) {
  const navigate = useNavigate();
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const requiresCategory = resource.endpoint === 'books' && !categories.length;

  async function save(event) {
    event.preventDefault();
    setErrors({});
    setMessage('');
    const form = new FormData(event.currentTarget);
    const data = Object.fromEntries(resource.fields.map(({ name, type }) => {
      const value = form.get(name).trim();
      if (type === 'number' || type === 'select') return [name, Number(value)];
      return [name, type === 'textarea' ? value || null : value];
    }));
    setBusy(true);
    try {
      const saved = await request(resource.endpoint, {
        id: record?.id,
        method: record ? 'PUT' : 'POST',
        data,
      });
      navigate(`${resource.path}/${saved.id}`);
    } catch (error) {
      setErrors(error.fields ?? {});
      if (!Object.keys(error.fields ?? {}).some((field) => resource.fields.some(({ name }) => name === field))) {
        setMessage(error.message);
      }
    } finally {
      setBusy(false);
    }
  }

  function clearError(name) {
    setErrors((previous) => ({ ...previous, [name]: undefined }));
  }

  return (
    <form className="panel form-panel" onSubmit={save}>
      {message && <div className="error-box" role="alert">{message}</div>}
      {requiresCategory && (
        <p className="error-box">Kategori diperlukan. <Link className="record-link" to="/kategori/tambah">Tambah kategori</Link> terlebih dahulu.</p>
      )}
      {resource.fields.map((field) => (
        <Field
          key={field.name}
          field={field}
          value={record?.[field.name]}
          error={errors[field.name]}
          categories={categories}
          clearError={clearError}
        />
      ))}
      <div className="flex flex-wrap gap-2 pt-2">
        <button className="button button-primary" disabled={busy || requiresCategory} type="submit">
          {busy ? 'Menyimpan…' : 'Simpan'}
        </button>
        <Link className="button button-secondary" to={record ? `${resource.path}/${record.id}` : resource.path}>Batal</Link>
      </div>
    </form>
  );
}

export default function FormPage({ resource }) {
  const { id } = useParams();
  const load = useCallback(async (signal) => {
    const [record, categories] = await Promise.all([
      id ? request(resource.endpoint, { id, signal }) : null,
      resource.endpoint === 'books' ? request('categories', { signal }) : [],
    ]);
    return { record, categories };
  }, [id, resource]);
  const data = useLoad(id ?? 'new', load);

  return (
    <>
      <Link className="back-link" to={resource.path}>← {resource.plural}</Link>
      <header className="page-heading"><h1>{id ? 'Ubah' : 'Tambah'} {resource.label}</h1></header>
      <Status {...data} />
      {data.data && <Editor resource={resource} {...data.data} />}
    </>
  );
}
