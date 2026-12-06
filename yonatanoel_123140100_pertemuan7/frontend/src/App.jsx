import { Link, Navigate, NavLink, Route, Routes } from 'react-router-dom';
import DetailPage from './pages/DetailPage';
import FormPage from './pages/FormPage';
import ListPage from './pages/ListPage';
import { books, categories } from './resources';

export default function App() {
  return (
    <>
      <header className="site-header">
        <div className="site-header-inner">
          <Link to="/buku" className="brand">Katalog Perpustakaan</Link>
          <nav aria-label="Navigasi utama">
            <NavLink to="/buku">Buku</NavLink>
            <NavLink to="/kategori">Kategori</NavLink>
          </nav>
        </div>
      </header>
      <main className="content">
        <Routes>
          <Route path="/" element={<Navigate to="/buku" replace />} />
          {[books, categories].flatMap((resource) => [
            <Route key={resource.path} path={resource.path} element={<ListPage key={resource.path} resource={resource} />} />,
            <Route key={`${resource.path}/tambah`} path={`${resource.path}/tambah`} element={<FormPage key={resource.path} resource={resource} />} />,
            <Route key={`${resource.path}/:id`} path={`${resource.path}/:id`} element={<DetailPage key={resource.path} resource={resource} />} />,
            <Route key={`${resource.path}/:id/ubah`} path={`${resource.path}/:id/ubah`} element={<FormPage key={resource.path} resource={resource} />} />,
          ])}
          <Route path="*" element={<Navigate to="/buku" replace />} />
        </Routes>
      </main>
    </>
  );
}
