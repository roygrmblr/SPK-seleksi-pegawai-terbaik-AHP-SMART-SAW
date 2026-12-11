from datetime import datetime

from sqlalchemy import (Column, DateTime, Enum, Float, ForeignKey, Integer,
                        String, Text, UniqueConstraint, create_engine)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from config import DB_URL

Base = declarative_base()


class Pegawai(Base):
    __tablename__ = "pegawai"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nip = Column(String(20), unique=True, nullable=False)
    nama = Column(String(100), nullable=False)
    jabatan = Column(String(80), nullable=False)
    divisi = Column(String(60), nullable=False)
    tgl_masuk = Column(String(10))
    penilaian = relationship("Penilaian", back_populates="pegawai",
                             cascade="all, delete-orphan")


class Kriteria(Base):
    __tablename__ = "kriteria"
    id = Column(Integer, primary_key=True, autoincrement=True)
    kode = Column(String(5), unique=True, nullable=False)
    nama = Column(String(80), nullable=False)
    atribut = Column(Enum("benefit", "cost"), nullable=False, default="benefit")
    satuan = Column(String(30))
    keterangan = Column(Text)
    penilaian = relationship("Penilaian", back_populates="kriteria",
                             cascade="all, delete-orphan")


class Penilaian(Base):
    __tablename__ = "penilaian"
    __table_args__ = (UniqueConstraint("pegawai_id", "kriteria_id"),)
    id = Column(Integer, primary_key=True, autoincrement=True)
    pegawai_id = Column(Integer, ForeignKey("pegawai.id", ondelete="CASCADE"), nullable=False)
    kriteria_id = Column(Integer, ForeignKey("kriteria.id", ondelete="CASCADE"), nullable=False)
    nilai = Column(Float, nullable=False, default=0)
    pegawai = relationship("Pegawai", back_populates="penilaian")
    kriteria = relationship("Kriteria", back_populates="penilaian")


class PerbandinganAHP(Base):
    """Nilai perbandingan berpasangan kriteria_i terhadap kriteria_j (segitiga atas)."""
    __tablename__ = "perbandingan_ahp"
    __table_args__ = (UniqueConstraint("kriteria_i", "kriteria_j"),)
    id = Column(Integer, primary_key=True, autoincrement=True)
    kriteria_i = Column(Integer, ForeignKey("kriteria.id", ondelete="CASCADE"), nullable=False)
    kriteria_j = Column(Integer, ForeignKey("kriteria.id", ondelete="CASCADE"), nullable=False)
    nilai = Column(Float, nullable=False, default=1)


class HasilSeleksi(Base):
    __tablename__ = "hasil_seleksi"
    id = Column(Integer, primary_key=True, autoincrement=True)
    periode = Column(String(40), nullable=False)
    pegawai_id = Column(Integer, ForeignKey("pegawai.id", ondelete="CASCADE"), nullable=False)
    skor_smart = Column(Float, nullable=False)
    skor_saw = Column(Float, nullable=False)
    peringkat = Column(Integer, nullable=False)
    disimpan = Column(DateTime, default=datetime.now)
    pegawai = relationship("Pegawai")


engine = create_engine(DB_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db():
    Base.metadata.create_all(bind=engine)
