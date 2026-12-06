export const books = {
  path: '/buku',
  endpoint: 'books',
  plural: 'Daftar buku',
  label: 'buku',
  titleKey: 'title',
  description: 'Kelola judul, penulis, dan kategori koleksi perpustakaan.',
  columns: [
    { key: 'title', label: 'Judul buku' },
    { key: 'code', label: 'Kode' },
    { key: 'category', label: 'Kategori', display: (book) => book.category.name },
    { key: 'author', label: 'Penulis' },
    { key: 'publication_year', label: 'Tahun' },
  ],
  fields: [
    { name: 'code', label: 'Kode buku', minLength: 3, maxLength: 24, pattern: '[A-Za-z0-9\\-]{3,24}', placeholder: 'FIK-003' },
    { name: 'title', label: 'Judul', minLength: 2, maxLength: 150 },
    { name: 'author', label: 'Penulis', minLength: 2, maxLength: 100 },
    { name: 'publication_year', label: 'Tahun terbit', type: 'number', min: 1, max: 9999 },
    { name: 'category_id', label: 'Kategori', type: 'select' },
  ],
};

export const categories = {
  path: '/kategori',
  endpoint: 'categories',
  plural: 'Daftar kategori',
  label: 'kategori',
  titleKey: 'name',
  description: 'Atur kategori untuk mengelompokkan buku dalam katalog.',
  columns: [
    { key: 'name', label: 'Nama kategori' },
    { key: 'description', label: 'Deskripsi' },
  ],
  fields: [
    { name: 'name', label: 'Nama kategori', minLength: 2, maxLength: 80 },
    { name: 'description', label: 'Deskripsi', type: 'textarea', maxLength: 300, optional: true },
  ],
};
