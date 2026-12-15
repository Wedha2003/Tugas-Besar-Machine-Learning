"""Membuat PDF laporan Tugas Besar Part 3.
1. Taruh screenshot di folder screenshots/ dengan nama:
     colab_download_1.png, colab_download_2.png, ...   (proses download model di Colab)
     github.png                                        (halaman repo GitHub, opsional)
2. Jalankan:  python buat_laporan.py --github https://github.com/USERNAME/NAMA-REPO
Pip tambahan yang dibutuhkan:  pip install reportlab pillow"""
import argparse, glob, os
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak

ap = argparse.ArgumentParser(); ap.add_argument("--github", default="[TEMPEL LINK GITHUB DI SINI]")
ap.add_argument("--out", default="Laporan_Tugas_Besar_ML_Part3.pdf"); a = ap.parse_args()
NAVY, TEAL = colors.HexColor("#12284C"), colors.HexColor("#1A9E8F"); W = A4[0] - 3 * cm
B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=6, alignment=4)
H1 = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=14, textColor=NAVY, spaceBefore=10, spaceAfter=6)
CAP = ParagraphStyle("c", parent=B, fontSize=9, textColor=colors.grey, alignment=1)
def pic(path, maxh=16 * cm):
    w, h = Image.open(path).size; r = min(W / w, maxh / h); return RLImage(path, w * r, h * r)
S = [Paragraph("TUGAS BESAR MACHINE LEARNING – PART 3", ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=11, textColor=TEAL, spaceAfter=6)),
     Paragraph("Pengembangan Sistem Prediksi Harga Sewa Kos di Wilayah Jabodetabek Menggunakan Algoritma Random Forest Regression Berbasis Web", ParagraphStyle("tt", fontName="Helvetica-Bold", fontSize=17, leading=22, textColor=NAVY, spaceAfter=10)),
     Paragraph("Nama: Wedha Tama Putra &nbsp;|&nbsp; NPM: 202343501526<br/>Program Studi Teknik Informatika, Universitas Indraprasta PGRI", B),
     Paragraph("Link GitHub aplikasi", H1), Paragraph(f'<link href="{a.github}" color="blue">{a.github}</link>', B),
     Paragraph("1. Download model dari Google Colab", H1),
     Paragraph("Model hasil tuning (Random Forest dan Gradient Boosting) disimpan dari Google Colab ke file <b>model_harga_kos.joblib</b> lalu di-download. Model scikit-learn disimpan dengan joblib (format .joblib/.pkl) karena .pth adalah format PyTorch.", B)]
shots = sorted(glob.glob("screenshots/colab_download_*.png"))
for i, f in enumerate(shots, 1): S += [pic(f, 11 * cm), Paragraph(f"Gambar {i}. Proses download model di Google Colab", CAP), Spacer(1, 6)]
if not shots: S.append(Paragraph("<i>[Belum ada screenshot: simpan di screenshots/colab_download_1.png dst.]</i>", B))
S += [PageBreak(), Paragraph("2. Aplikasi yang dikembangkan", H1),
      Paragraph("Aplikasi dibuat dengan Flask (backend) dan Vue.js (antarmuka). Model sudah masuk ke source code (folder <b>model/</b>) dan dimuat langsung oleh <b>app.py</b>. Pengguna mengisi wilayah, kecamatan, tipe kos, luas kamar, listrik, dan fasilitas, lalu aplikasi menampilkan estimasi harga sewa per bulan beserta kisaran wajarnya.", B)]
for f, cap in [("screenshots/app_prediksi.png", "Halaman prediksi harga"), ("screenshots/app_model.png", "Halaman performa model")]:
    if os.path.exists(f): S += [pic(f, 11 * cm), Paragraph(cap, CAP), Spacer(1, 6)]
if os.path.exists("screenshots/github.png"): S += [Paragraph("3. Repository GitHub", H1), pic("screenshots/github.png", 11 * cm)]
SimpleDocTemplate(a.out, pagesize=A4, leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm).build(S)
print("Selesai:", a.out)
