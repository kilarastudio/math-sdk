# Keno Chain: mode bonus yang bermain berbeda (lembar desain)

Tanggal 2026-12-01. Status: **bentuk A dipilih pengguna dan dibangun (math v4). Hasil akhirnya di
`MATH.md`, bagian "Math v4".** Lembar ini disimpan sebagai catatan usulan.

**Koreksi:** angka bentuk A di bawah berasal dari skrip studi yang ternyata salah hitung (massa di
atas cap terhitung ganda); skrip itu sudah dihapus. Angka yang benar ada di `MATH.md`: lebih baik
di balik modal (26% sampai 28%), dan tangga 10 angka memakai langkah 3, bukan 4.

## Masalah yang dipecahkan

Unbroken Chain (10×) dan Golden Chain (100×) sekarang adalah satu ronde keno dengan 12 tarikan.
Lima reviewer buta (2026-12-01) menulis "mode bonus bermain seperti ronde biasa dengan warna lain"
dan memberi kedalaman 5 di kelima penilaian. Engine menolak v2 dengan "Limited gameplay depth" dan
"Weak Burst concept". Review math 30 November juga mencatat pembelian jarang balik modal.

Keadaan sekarang, sebagai pembanding:

| Mode | Std | Menang | Balik modal | Kemenangan khas | Puncak | Peluang puncak |
| --- | --- | --- | --- | --- | --- | --- |
| chain_8 | 26,0 | 47% | 9,6% | 0,25× harga | 50.000× | 1 banding 158 ribu |
| chain_10 | 16,0 | 89% | 15,3% | 0,35× | 50.000× | 1 banding 1,0 juta |
| chainmax_8 | 8,6 | 47% | 17,5% | 0,6× | 100.000× | 1 banding 62 ribu |
| chainmax_10 | 6,8 | 66% | 18,9% | 0,5× | 100.000× | 1 banding 100 ribu |

## Batas yang berlaku untuk semua bentuk

- Tanpa pilihan pemain sesudah membeli (aturan Engine): semuanya berjalan otomatis.
- Tetap 20 mode: empat mode bonus yang ada diganti, bukan ditambah. Mode dasar tidak disentuh.
- Harga tetap 10× dan 100×; RTP 96,5% sampai 96,7%; bayaran kelipatan 0,1×.
- Angka pemain tetap 8 atau 10, dipilih sebelum membeli seperti sekarang.

## Bentuk A: Rantai terbawa (saran saya)

**Yang dilihat pemain.** Satu pembelian = **5 tarikan** berturut-turut, tiap tarikan 10 bola di
papan yang sama. Setiap angka yang kena menambah satu mata rantai, dan rantai itu **tidak pernah
putus atau turun** sampai pembelian selesai. Tiap 3 mata rantai (4 untuk 10 angka) pengali naik
satu tingkat. Tiap tarikan dibayar `tabel[jumlah kena di tarikan itu] × pengali saat itu × lucky`.
Tarikan kelima dibayar dengan pengali tertinggi, jadi ketegangan naik sampai akhir.

- Awal: pengali 1×, rantai kosong. Tengah: rantai memanjang, pengali naik. Akhir: tarikan
  terakhir bernilai paling besar, lalu ringkasan total.
- **Golden Chain**: mulai dengan 6 mata rantai (langsung 3×) dan 3 lucky number di tiap tarikan.
- Lama: sekitar 15 sampai 20 detik (turbo lebih singkat).
- Nama "Unbroken Chain" akhirnya berarti harfiah: rantainya memang tidak putus.

**Angka.** Dua setelan dihitung; keduanya contoh bentuk, belum tabel akhir.

| Setelan | Tangga pengali | Std | Menang | Balik modal | Khas | ≥ 100× harga | Puncak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 landai, chain_8 | 1·2·3·5·10·15·25 | 3,3 | 85% | 23% | 0,36× | 1 banding 10.700 | praktis tidak tercapai |
| A1 landai, chainmax_8 | sama | 2,8 | 85% | 23% | 0,35× | 1 banding 14.900 | 1 banding 15 juta |
| **A2 curam, chain_8** | 1·2·3·5·10·25·50·100 | 6,9 | 85% | 17% | 0,20× | 1 banding 2.100 | 50.000×, 1 banding 6,8 juta |
| **A2 curam, chainmax_8** | sama | 5,7 | 85% | 17% | 0,15× | 1 banding 2.700 | 100.000×, 1 banding 321 ribu |

Yang berubah dibanding sekarang: pembelian menang di 85% (tadinya 47%) dan balik modal 17%
sampai 23% (tadinya 10% sampai 18%), dengan std jauh lebih rendah. Lima tarikan yang dijumlah
meratakan hasil; itu sifat bentuknya. Dengan tangga landai (A1) puncak 100.000× tidak lagi
tercapai, dan kemenangan tertinggi game menjadi 50.000× dari Yolo. Tangga curam (A2) menjaga
puncaknya.

## Bentuk B: Tahan rantai (angka menempel, tiga nyawa)

**Yang dilihat pemain.** Bola ditarik satu per satu. Angka yang kena **menempel** di papan.
Pemain punya 3 nyawa: bola yang tidak menambah angka baru memakan satu nyawa; angka baru
mengembalikan nyawa ke 3. Selesai bila nyawa habis atau semua angka terkena. Dibayar sekali di
akhir: `tabel[jumlah angka menempel] × jumlah nilai lucky`. Ini tata bahasa "hold and win" di slot.

| Setelan | Std | Menang | Balik modal | Khas | ≥ 100× harga | Semua angka kena |
| --- | --- | --- | --- | --- | --- | --- |
| chain_8, 1 bola per tarikan | 8,9 sampai 21 | 21% sampai 49% | 9% sampai 11% | 0× | 1 banding 570 sampai 1.380 | 1 banding 62 ribu |
| chain_8, 2 bola per tarikan | 5,8 sampai 9,4 | 54% sampai 74% | 7% sampai 12% | 0,02× | 1 banding 1.000 sampai 1.700 | 1 banding 563 |

Paling berbeda di layar, tetapi angkanya lebih buruk dari sekarang: dengan 1 bola per tarikan,
51% pembelian berakhir tanpa satu angka pun dalam 4 sampai 5 bola. Supaya layak, pembelian harus
mulai dengan beberapa angka sudah menempel; itu belum saya hitung. Perlu satu putaran desain lagi.

## Bentuk C: Lima ronde biasa dengan pengali naik

Lima ronde seperti sekarang berturut-turut; pengali bersama naik +1 tiap ronde yang menang.
Paling murah dibuat (ronde yang ada dipakai ulang), tetapi paling dekat dengan keluhan reviewer:
tetap "ronde biasa, lima kali". Tidak saya hitung dan tidak saya sarankan.

## Saran

**Bentuk A dengan tangga curam (A2).** Alasannya:

1. Punya awal, tengah dan akhir yang terbaca tanpa penjelasan: rantai memanjang, pengali naik.
2. Memperbaiki temuan math sekaligus: pembelian hampir selalu memberi sesuatu.
3. Menjaga 100.000× sebagai puncak game.
4. Memakai yang sudah ada di layar (papan, rantai kuningan, meter, lucky number); yang baru
   hanya penghitung tarikan, tangga pengali dan ringkasan akhir.

Risiko yang jujur: seorang reviewer masih bisa membacanya sebagai "lima tarikan keno". Bentuk B
lebih jauh dari keno biasa, tetapi belum punya angka yang layak.

## Yang Anda putuskan

1. **Bentuk**: A (saran), B (perlu satu putaran desain lagi), atau C.
2. **Bila A, tangganya**: curam A2 (puncak tetap, balik modal 17%) atau landai A1 (balik modal
   23%, puncak game turun ke 50.000×).
3. **Golden Chain**: mulai dengan 6 mata rantai dan 3 lucky number, atau usul lain.
4. **Jumlah tarikan**: 5 (saran), atau lebih pendek.

## Pekerjaan sesudah Anda memilih (bentuk A)

- Math, sekitar 1 hari: aturan baru di `rules.py`; hitungan pasti per kelas kemenangan; buku
  dari jalur contoh tiap kelas; hitungan kedua terpisah (`exact_check.py`); `verify_books.py`;
  tabel dicari dengan pengoptimal sampai RTP dan sasaran rasa tercapai; `readme.txt`, `MATH.md`.
- Frontend, sekitar 2 hari: event per tarikan; layar bonus (penghitung tarikan, tangga pengali,
  rantai terbawa, ringkasan akhir); replay; teks aturan di 16 bahasa; uji ulang penuh.
- Review buta ulang untuk melihat apakah kedalaman bergerak dari 5.

## Batas hitungan ini

- Bentuk A: lucky number dihitung lepas dari jumlah kena di tarikan yang sama (pendekatan; hitungan
  akhir akan tepat). Tabel contoh belum dioptimalkan: RTP contoh 95,6% sampai 96,6%.
- Mode 10 angka untuk A2 belum dihitung; A1 10 angka mirip A1 8 angka (std 3,0 sampai 3,2).
- Patokan pasar untuk bonus keno bertahap belum saya periksa (daftar burst Engine, Engine Players).
