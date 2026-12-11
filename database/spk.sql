
/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `hasil_seleksi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `hasil_seleksi` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `periode` varchar(40) NOT NULL,
  `pegawai_id` int(11) NOT NULL,
  `skor_smart` float NOT NULL,
  `skor_saw` float NOT NULL,
  `peringkat` int(11) NOT NULL,
  `disimpan` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `pegawai_id` (`pegawai_id`),
  CONSTRAINT `hasil_seleksi_ibfk_1` FOREIGN KEY (`pegawai_id`) REFERENCES `pegawai` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `hasil_seleksi` WRITE;
/*!40000 ALTER TABLE `hasil_seleksi` DISABLE KEYS */;
/*!40000 ALTER TABLE `hasil_seleksi` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `kriteria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `kriteria` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `kode` varchar(5) NOT NULL,
  `nama` varchar(80) NOT NULL,
  `atribut` enum('benefit','cost') NOT NULL,
  `satuan` varchar(30) DEFAULT NULL,
  `keterangan` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `kode` (`kode`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `kriteria` WRITE;
/*!40000 ALTER TABLE `kriteria` DISABLE KEYS */;
INSERT INTO `kriteria` VALUES (1,'C1','Kualitas Hasil Kerja','benefit','Skor 1-100','Ketepatan, kerapian, dan capaian target pekerjaan menurut atasan langsung.'),(2,'C2','Kehadiran','benefit','Persen (%)','Persentase hari hadir tepat waktu selama satu tahun penilaian.'),(3,'C3','Tanggung Jawab','benefit','Skor 1-100','Kesanggupan menyelesaikan tugas tanpa diingatkan dan menjaga aset kantor.'),(4,'C4','Kerja Sama Tim','benefit','Skor 1-100','Penilaian 360 derajat dari rekan satu divisi dan divisi lain.'),(5,'C5','Pelanggaran Disiplin','cost','Kali per tahun','Jumlah teguran tertulis, keterlambatan berat, dan pelanggaran SOP.');
/*!40000 ALTER TABLE `kriteria` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `pegawai`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pegawai` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nip` varchar(20) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `jabatan` varchar(80) NOT NULL,
  `divisi` varchar(60) NOT NULL,
  `tgl_masuk` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nip` (`nip`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pegawai` WRITE;
/*!40000 ALTER TABLE `pegawai` DISABLE KEYS */;
INSERT INTO `pegawai` VALUES (1,'SKM-2019-014','Andini Rahmawati','Staf Administrasi','Keuangan','2019-03-11'),(2,'SKM-2020-021','Bayu Pratama','Teknisi Mesin','Operasional','2020-07-01'),(3,'SKM-2018-007','Citra Lestari','Staf Rekrutmen','HRD','2018-01-15'),(4,'SKM-2021-032','Dimas Saputra','Sales Executive','Pemasaran','2021-02-22'),(5,'SKM-2019-018','Eka Wulandari','Customer Service','Pelayanan','2019-09-02'),(6,'SKM-2022-040','Fajar Nugroho','Staf Gudang','Operasional','2022-05-09'),(7,'SKM-2017-003','Gita Maharani','Akuntan','Keuangan','2017-08-14'),(8,'SKM-2018-010','Hendra Wijaya','Supervisor Produksi','Operasional','2018-04-23'),(9,'SKM-2020-025','Indah Permatasari','Staf IT Support','Teknologi Informasi','2020-11-16'),(10,'SKM-2021-036','Joko Susilo','Driver Distribusi','Operasional','2021-10-04');
/*!40000 ALTER TABLE `pegawai` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `penilaian`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `penilaian` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `pegawai_id` int(11) NOT NULL,
  `kriteria_id` int(11) NOT NULL,
  `nilai` float NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `pegawai_id` (`pegawai_id`,`kriteria_id`),
  KEY `kriteria_id` (`kriteria_id`),
  CONSTRAINT `penilaian_ibfk_1` FOREIGN KEY (`pegawai_id`) REFERENCES `pegawai` (`id`) ON DELETE CASCADE,
  CONSTRAINT `penilaian_ibfk_2` FOREIGN KEY (`kriteria_id`) REFERENCES `kriteria` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=51 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `penilaian` WRITE;
/*!40000 ALTER TABLE `penilaian` DISABLE KEYS */;
INSERT INTO `penilaian` VALUES (1,1,1,88),(2,1,2,97),(3,1,3,85),(4,1,4,82),(5,1,5,2),(6,2,1,92),(7,2,2,93),(8,2,3,88),(9,2,4,79),(10,2,5,2),(11,3,1,85),(12,3,2,98),(13,3,3,90),(14,3,4,91),(15,3,5,1),(16,4,1,95),(17,4,2,89),(18,4,3,80),(19,4,4,85),(20,4,5,3),(21,5,1,83),(22,5,2,96),(23,5,3,87),(24,5,4,93),(25,5,5,1),(26,6,1,78),(27,6,2,91),(28,6,3,76),(29,6,4,80),(30,6,5,4),(31,7,1,90),(32,7,2,95),(33,7,3,92),(34,7,4,84),(35,7,5,1),(36,8,1,87),(37,8,2,94),(38,8,3,89),(39,8,4,88),(40,8,5,2),(41,9,1,91),(42,9,2,92),(43,9,3,86),(44,9,4,90),(45,9,5,1),(46,10,1,80),(47,10,2,88),(48,10,3,78),(49,10,4,83),(50,10,5,5);
/*!40000 ALTER TABLE `penilaian` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `perbandingan_ahp`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `perbandingan_ahp` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `kriteria_i` int(11) NOT NULL,
  `kriteria_j` int(11) NOT NULL,
  `nilai` float NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `kriteria_i` (`kriteria_i`,`kriteria_j`),
  KEY `kriteria_j` (`kriteria_j`),
  CONSTRAINT `perbandingan_ahp_ibfk_1` FOREIGN KEY (`kriteria_i`) REFERENCES `kriteria` (`id`) ON DELETE CASCADE,
  CONSTRAINT `perbandingan_ahp_ibfk_2` FOREIGN KEY (`kriteria_j`) REFERENCES `kriteria` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `perbandingan_ahp` WRITE;
/*!40000 ALTER TABLE `perbandingan_ahp` DISABLE KEYS */;
INSERT INTO `perbandingan_ahp` VALUES (1,1,2,2),(2,1,3,3),(3,1,4,4),(4,1,5,5),(5,2,3,2),(6,2,4,3),(7,2,5,4),(8,3,4,2),(9,3,5,3),(10,4,5,2);
/*!40000 ALTER TABLE `perbandingan_ahp` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

