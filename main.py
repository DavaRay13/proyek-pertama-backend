# 1. IMPORT "PERKAKAS"
# Kita panggil semua alat yang kita butuhkan
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from sqlalchemy.ext.declarative import declarative_base

# -------------------------------------------------------------------
# 2. KABEL KONEKSI ke "Brankas" (PostgreSQL)
# -------------------------------------------------------------------
# GANTI 'PASSWORD_ANDA' dengan password yang Anda buat di psql
DATABASE_URL = "postgresql://postgres:Katasandi130305@localhost:5432/todo_app_db"

# -------------------------------------------------------------------
# 3. PENGATURAN "MESIN" & "LOKET" (SQLAlchemy)
# -------------------------------------------------------------------
# Buat "Mesin" yang akan berbicara dengan Postgres
engine = create_engine(DATABASE_URL)

# Buat "Resep Loket" (SessionLocal) untuk membuat sesi komunikasi
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Buat "Cetakan Dasar" (Base) untuk semua "Kolom Buku Catatan" kita
Base = declarative_base() # Anda mungkin perlu import ini: from sqlalchemy.ext.declarative import declarative_base

# -------------------------------------------------------------------
# 4. CETAKAN "KOLOM BUKU CATATAN" (Model SQLAlchemy)
# -------------------------------------------------------------------
# Kita mendesain tabel 'todos' kita
class Todo(Base):
    __tablename__ = "todos" # Nama "Lemari Arsip" (tabel)

    # Kolom-kolomnya:
    id = Column(Integer, primary_key=True, index=True) # Nomor urut otomatis
    title = Column(String, index=True) # Judul tugas (teks)
    completed = Column(Boolean, default=False) # Status (Sudah/Belum)

# -------------------------------------------------------------------
# 5. CETAKAN "FORMULIR PESANAN" (Model Pydantic)
# -------------------------------------------------------------------
# Ini adalah "Penjaga Pintu" untuk data yang MASUK

# Formulir untuk MEMBUAT tugas (hanya butuh 'title')
class TodoCreate(BaseModel):
    title: str

# Formulir untuk MEMBACA tugas (menampilkan semua data)
class TodoItem(BaseModel):
    id: int
    title: str
    completed: bool

    # Ini konfigurasi agar Pydantic mau membaca data dari SQLAlchemy
    class Config:
        orm_mode = True

# -------------------------------------------------------------------
# 6. BUAT TABEL DI "BRANKAS" (PENTING!)
# -------------------------------------------------------------------
# Perintah ini bilang ke "Mesin": "Cek 'Brankas', 
# jika 'Lemari Arsip' (tabel) 'todos' belum ada, TOLONG BUATKAN."
Base.metadata.create_all(bind=engine)

# -------------------------------------------------------------------
# 7. INISIALISASI "MANAJER RESTORAN" (FastAPI)
# -------------------------------------------------------------------
app = FastAPI()

# -------------------------------------------------------------------
# 8. FUNGSI BANTUAN "BUKA-TUTUP LOKET" (Dependency)
# -------------------------------------------------------------------
# Ini adalah "Prosedur Canggih" untuk mengelola sesi database
def get_db():
    db = SessionLocal() # Buka "Loket"
    try:
        yield db # Berikan "Loket" (db) ke pelanggan
    finally:
        db.close() # SELALU tutup "Loket" setelah selesai

# -------------------------------------------------------------------
# 9. "PAPAN PERINTAH" (ENDPOINTS CRUD)
# -------------------------------------------------------------------

# --- CREATE ---
# "Papan Perintah" untuk MEMBUAT tugas baru
# Alamat: /todos/
# Metode: POST (karena kita mengirim data baru)
@app.post("/todos/", response_model=TodoItem)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    # Buat "Stempel" (Objek Todo) versi Python
    db_todo = Todo(title=todo.title) 
    # Taruh "Stempel" di "Loket" (Sesi)
    db.add(db_todo)
    # "Stempel!" (Simpan permanen ke "Brankas")
    db.commit()
    # Ambil data baru (supaya dapat 'id' yang dibuat otomatis)
    db.refresh(db_todo)
    # Kembalikan ke pelanggan sebagai bukti
    return db_todo

# --- READ (SEMUA) ---
# "Papan Perintah" untuk MELIHAT SEMUA tugas
# Alamat: /todos/
# Metode: GET (karena kita meminta data)
@app.get("/todos/", response_model=list[TodoItem])
def read_todos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Minta "Loket" untuk cari semua data di "Lemari Arsip" 'Todo'
    todos = db.query(Todo).offset(skip).limit(limit).all()
    return todos

# --- READ (SATU) ---
# "Papan Perintah" untuk MELIHAT SATU tugas
# Alamat: /todos/{todo_id} (misal: /todos/1)
# Metode: GET
@app.get("/todos/{todo_id}", response_model=TodoItem)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    # Minta "Loket" cari satu 'Todo' yang ID-nya cocok
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if db_todo is None:
        # Jika tidak ada, lempar error "Tidak Ditemukan"
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo

# --- UPDATE ---
# "Papan Perintah" untuk MENGUBAH tugas
# Alamat: /todos/{todo_id}
# Metode: PUT (karena kita mengganti data yang ada)
@app.put("/todos/{todo_id}", response_model=TodoItem)
def update_todo(todo_id: int, todo: TodoCreate, db: Session = Depends(get_db)):
    # Cari dulu datanya
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Ubah datanya di "Objek Python"
    db_todo.title = todo.title
    # Anda juga bisa tambahkan: db_todo.completed = ...
    
    # "Stempel!" (Simpan perubahan)
    db.commit()
    # Ambil data baru
    db.refresh(db_todo)
    return db_todo

# --- DELETE ---
# "Papan Perintah" untuk MENGHAPUS tugas
# Alamat: /todos/{todo_id}
# Metode: DELETE
@app.delete("/todos/{todo_id}", response_model=TodoItem)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    # Cari dulu datanya
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Minta "Loket" untuk hapus
    db.delete(db_todo)
    # "Stempel!"
    db.commit()
    return db_todo