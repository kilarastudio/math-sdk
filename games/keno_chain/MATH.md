# Keno Chain: desain math

Status: **math v4** untuk mode bonus (2026-12-01, lihat bagian "Math v4"; belum di-commit, belum
diberi tag, belum diunggah) di atas **math v3**, dibangun 2026-11-28, susunan dan tabel akhir 2026-11-30, tag git
`keno-chain-math-v3` (`4c85605`). **Belum diunggah ke Studio.** Menggantikan v2 (tag `keno-chain-math-v2`, diunggah 2026-11-27), yang ditolak
reviewer Engine pada 2026-11-28 dengan tag "Weak Burst concept" dan "Limited gameplay depth".

Riwayat: v1 = tag `keno-chain-math-v1` (Low dan High). v2 = tag `keno-chain-math-v2` (Calm, Bold,
Wild × 3, 4, 5, 6, 8, 10 angka; lucky ball menambah satu tingkat meter).

Nama untuk pemain: lucky number, lucky ball, lucky round. Di kode dan di buku namanya masih
`kilau` (`kilau`, `kilauValues`, `kilauRound`, `kilauHits`).

## Math v4, 2026-12-01: mode bonus lima tarikan dengan rantai terbawa

Dipilih pengguna 2026-12-01 ("A setuju": bentuk A dengan tangga curam, Golden Chain mulai dengan
6 mata rantai dan 3 lucky number, lima tarikan). Alasannya: lima reviewer buta dan Engine membaca
mode bonus sebagai "ronde biasa dengan warna lain" (kedalaman 5).

**Aturan.** Satu pembelian = 5 tarikan dari 10 bola di angka yang sama. Tiap angka kena menambah
satu mata rantai yang tidak pernah hilang. Pengali rantai naik satu tingkat tiap 3 mata rantai:
1 · 2 · 3 · 5 · 10 · 25 · 50 · 100. Lucky number baru ditandai di tiap tarikan (Unbroken 1,
Golden 3). Tiap tarikan membayar `tabel[kena] × pengali rantai sesudah kenanya × lucky`; pembelian
membayar jumlahnya, paling banyak top win mode. Tanpa pengali streak, ronde lucky dan bola
tambahan. Rinciannya di `readme.txt`.

**Yang berbeda dari lembar usulan (`MATH-bonus-v4.md`).**
- Angka contoh A2 di lembar itu salah (skrip studinya menghitung ganda massa di atas cap): RTP
  contoh sebenarnya 85% dan 75%, bukan 96%. Hitungan sekarang (`bonus_calculations.py`) dicek
  dengan pecahan pasti dan simulasi terpisah.
- Langkah tangga 3 mata rantai untuk 8 dan 10 angka (usulan: 4 untuk 10 angka). Dengan 4, tingkat
  teratas dicapai 1 banding 23 juta dan top win tidak terjangkau.
- Bentuk tabel: badan rata dan ujung atas tinggi, bukan deret geometris. Hasilnya lebih baik dari
  yang dijanjikan lembar itu (balik modal 26% sampai 28%, bukan 17%).

**Hasil (hitungan pasti, lookup table terbit).**

| Mode | Tabel per tarikan | RTP | Std | Menang | Balik modal | Median | Top win | Peluang top |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chain_8 | 0 · 0 · 0,3 · 0,5 · 0,7 · 1,9 · 10 · 165 · 2500 | 96,655% | 7,43 | 99,5% | 26,5% | 0,56× | 50.000× | 1 banding 1,25 juta |
| chain_10 | 0 · 0 · 0,1 · 0,2 · 0,4 · 0,7 · 1,2 · 7,5 · 130 · 1500 · 5000 | 96,564% | 6,71 | 100% | 25,6% | 0,51× | 50.000× | 1 banding 2,04 juta |
| chainmax_8 | 0 · 0 · 0,5 · 0,7 · 1 · 2,7 · 13,5 · 200 · 5000 | 96,634% | 3,79 | 99,5% | 27,9% | 0,55× | 100.000× | 1 banding 177 ribu |
| chainmax_10 | 0 · 0 · 0,2 · 0,3 · 0,5 · 1,1 · 2,5 · 13 · 170 · 5000 · 5000 | 96,568% | 2,91 | 100% | 28,5% | 0,57× | 100.000× | 1 banding 433 ribu |

Pembanding v3: balik modal 9,6% sampai 18,9%, menang 47% sampai 89%, std 6,8 sampai 26. Std dan
median dalam kelipatan harga mode. Rata-rata mata rantai di akhir: 10 (chain_8), 12,5 (chain_10),
16 (chainmax_8), 18,5 (chainmax_10).

**Verifikasi (2026-12-01).**
- `verify_books.py`: tiap tarikan tiap buku dihitung ulang dari angkanya; rantai dan total
  diikuti; kena per tarikan dalam 0,35% dari tarikan nyata; simulasi tarikan nyata 2 juta
  pembelian per mode: 96,66% / 96,29% / 96,24% / 96,74% terhadap lookup 96,65% / 96,56% / 96,63%
  / 96,57% (dalam galat sampel).
- `exact_check.py`: rata-rata tanpa top win dengan pecahan pasti sama dengan hitungan (sampai
  12 angka); cap diuji dengan top win kecil, pecahan pasti, sama.
- Audit Engine (`math_audit.py`): uji kritis lolos, 0 kelas risiko gagal, tidak ada yang ditandai
  di chain_8 dan chain_10. chainmax: pita kemenangan di bawah 1× bet kosong (bayaran terkecilnya
  1,5× bet; wajar untuk mode 100×).
- `utils.rgs_verification`: format lolos; peringatan ETL untuk chainmax adalah angka SDK untuk
  mode berbayar yang sudah dikenal salah (lihat referensi pipeline), bukan batas Engine.

**Buku.** Total pembelian punya distribusi pasti; tiap buku membawa bagian peluangnya (lihat
`readme.txt`, "Books"). Sekitar 101 ribu buku per mode, 21 sampai 26 MB terkompresi.

**Belum dikerjakan.** Diunggah ke Studio (math di Studio masih v2), tag, commit.

## Perubahan 2026-12-01 (sesudah review berskor 30 November)

Pengguna meminta temuan math review diperbaiki dan menyerahkan pilihannya ("buat keputusan mu
sendiri"). Yang di bawah ini pilihan perancang, belum dilihat pengguna.

- **calm_10: tabel baru** 0 · 0 · 0,2 · 0,3 · 0,4 · 0,7 · 1 · 1,6 · 2,8 · 4 · 35 (tadinya
  … 1,1 · 1,4 · 1,7 · 5,6 · 8,1). Puncak 1.000× sekarang tercapai 1 banding 4.653.306 ronde
  (tadinya 1 banding 8.897.454, dekat patokan Engine 1 banding 10 juta). RTP 96,532%, std 2,99
  (tadinya 2,82), menang 80,1%, balik modal 23,4% (keduanya tidak berubah: ditentukan oleh
  peluang jumlah kena, bukan oleh tabel).
- **Mode bonus tidak diubah, dan alasannya.** Review mencatat pembelian jarang balik modal
  (chain_8 9,6%, chain_10 15,3%, chainmax_8 17,5%, chainmax_10 18,9%). Pencarian ulang
  (`design_tables.py`, 14 susunan sasaran) menunjukkan tabel sekarang sudah di batas: chain_10 dan
  chainmax_10 tidak bisa dinaikkan sama sekali tanpa kehilangan lebih banyak di tempat lain; chain_8
  hanya sampai 12,9% dengan std 26 → 10 dan puncak 1 banding 158 ribu → 3,4 juta; chainmax_8
  sampai 21,2% dengan std 8,6 → 4,8 dan puncak 1 banding 62 ribu → 605 ribu. Sebabnya struktural:
  rata-rata pengali di mode ini 3 sampai 6, jadi RTP dibawa oleh ronde berpengali, dan "balik
  modal" hanya naik bila ekor itu dipangkas. Itu menukar rasa yang Anda terima 30 November
  (8 angka lebih tajam) dengan angka yang tidak pernah menjadi tag reviewer. Bila Anda tetap
  ingin: pilihan paling murah adalah chainmax_8 = 0 · 0 · 0 · 17 · 33 · 67 · 145 · 295 · 870.
- Buku ke-20 mode dibangun ulang (`run.py`); `verify_books.py` cocok di 20 mode; `math_audit.py`:
  uji kritis lolos, 0 kelas risiko gagal, taruhan dasar terbesar $500. Batas Engine dibaca ulang
  dari halaman langsung 2026-12-01: tidak berubah.
- `math_targets.json`: rentang std calm_10 digeser ke 2,69 sampai 3,29 (±10% dari 2,99), karena
  tabelnya sengaja diubah.
- **Tag `keno-chain-math-v3` menunjuk ke tabel sebelum perubahan ini.** Belum diberi tag baru,
  belum diunggah ke Studio.

## Susunan dan tabel 2026-11-30 (menggantikan tabel 2026-11-28 di bawah)

Keputusan pengguna 2026-11-28 sampai 2026-11-30: lebih sedikit pilihan angka dan lebih banyak
pilihan risk; mode bonus dengan dua ukuran supaya pas 20 mode ("setuju"); "optimalkan math dan
capai target"; "aku ingin perbedaan feelnya berasa untuk pemain antar mode dan bonus nya".

- **Empat tingkat risk** seharga 1×: Calm, Bold, Wild dan **Yolo** (nama dari pengguna, 2026-11-30;
  tabelnya diterima pengguna hari yang sama).
- **Empat ukuran**: 4, 6, 8, 10 angka. 3 dan 5 angka dihapus: dengan 3 angka tabel hanya punya dua
  atau tiga nilai, terlalu sedikit untuk membedakan empat tingkat.
- **Mode bonus dengan 8 atau 10 angka**: Unbroken Chain (`chain_8`, `chain_10`, 10×) dan Golden
  Chain (`chainmax_8`, `chainmax_10`, 100×). 16 + 4 = 20 mode.
- Aturan ronde tidak berubah dari bagian di bawah (bola tambahan, lucky number berpengali, tangga
  rentetan, lucky round 1 dari 5).

### Rasa tiap tingkat, sebagai syarat pengoptimal

Seberapa sering sebuah mode menang hanya bisa mengambil beberapa nilai per ukuran (ditentukan oleh
"mulai membayar dari berapa kena"). Di dalam batas itu tabel dicari supaya tingkat bertetangga
berbeda pada hal yang dirasakan di ronde biasa, bukan hanya pada puncaknya:

- **Calm**: menang di kebanyakan ronde (70% sampai 92%), kecil.
- **Bold**: sepertiga sampai dua pertiga ronde menang, sekitar seperempat sampai sepertiga balik modal.
- **Wild**: lebih jarang menang, dan kemenangannya biasanya seharga taruhan atau lebih.
- **Yolo**: kebanyakan kemenangan hanya remah (balik modal 7% sampai 8%), hampir semuanya disimpan
  untuk puncak; kemenangan 100× ke atas paling sering di sini.
- **Unbroken Chain**: 10 angka hampir selalu memberi sesuatu (89%); 8 angka lebih jarang dan lebih tajam.
- **Golden Chain**: lebih sering balik modal daripada Unbroken Chain.

Yang tidak bisa dibedakan: di 4 angka Bold, Wild dan Yolo sama seringnya menang (26%, satu-satunya
pilihan selain 70%); bedanya di balik modal (26% / 14% / 7%) dan besar kemenangan.

### Hasil (hitungan pasti, 2026-11-30)

| Mode | Harga | RTP | Std | Menang | Menang ≥ harga | Kemenangan khas | ≥ 10× harga | ≥ 100× harga | Tertinggi | Peluangnya |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calm_4 | 1× | 96,622% | 1,92 | 70,0% | 33,8% | 0,8× | 1 banding 100 | 1 banding 241.885 | 150× | 1 banding 1.811.645 |
| calm_6 | 1× | 96,670% | 2,08 | 84,5% | 33,2% | 0,6× | 1 banding 214 | 1 banding 25.766 | 400× | 1 banding 334.056 |
| calm_8 | 1× | 96,622% | 2,60 | 92,4% | 32,4% | 0,6× | 1 banding 153 | 1 banding 20.914 | 750× | 1 banding 535.505 |
| calm_10 | 1× | 96,586% | 2,82 | 80,1% | 23,4% | 0,6× | 1 banding 106 | 1 banding 10.857 | 1.000× | 1 banding 8.897.454 |
| bold_4 | 1× | 96,602% | 3,88 | 26,1% | 26,1% | 2,4× | 1 banding 57 | 1 banding 8.353 | 500× | 1 banding 1.691.503 |
| bold_6 | 1× | 96,601% | 5,56 | 48,1% | 26,7% | 1× | 1 banding 86 | 1 banding 3.340 | 2.500× | 1 banding 5.974.405 |
| bold_8 | 1× | 96,673% | 6,49 | 66,6% | 30,0% | 0,6× | 1 banding 112 | 1 banding 4.054 | 3.000× | 1 banding 1.213.114 |
| bold_10 | 1× | 96,672% | 8,50 | 50,5% | 27,0% | 1× | 1 banding 91 | 1 banding 3.315 | 5.000× | 1 banding 1.442.870 |
| wild_4 | 1× | 96,636% | 7,91 | 26,1% | 14,1% | 1× | 1 banding 64 | 1 banding 1.521 | 1.500× | 1 banding 3.526.097 |
| wild_6 | 1× | 96,595% | 11,91 | 16,3% | 16,3% | 2,2× | 1 banding 57 | 1 banding 1.562 | 7.500× | 1 banding 6.878.874 |
| wild_8 | 1× | 96,636% | 14,00 | 32,8% | 25,1% | 1× | 1 banding 77 | 1 banding 1.718 | 10.000× | 1 banding 3.047.079 |
| wild_10 | 1× | 96,658% | 14,32 | 22,3% | 20,8% | 2,4× | 1 banding 56 | 1 banding 4.469 | 15.000× | 1 banding 3.137.450 |
| yolo_4 | 1× | 96,634% | 13,24 | 26,1% | 7,3% | 0,6× | 1 banding 90 | 1 banding 794 | 2.500× | 1 banding 1.811.645 |
| yolo_6 | 1× | 96,566% | 28,85 | 16,3% | 6,9% | 0,8× | 1 banding 91 | 1 banding 867 | 20.000× | 1 banding 6.878.874 |
| yolo_8 | 1× | 96,571% | 47,83 | 32,8% | 7,6% | 0,4× | 1 banding 103 | 1 banding 1.471 | 50.000× | 1 banding 6.518.495 |
| yolo_10 | 1× | 96,550% | 54,09 | 22,3% | 8,3% | 0,8× | 1 banding 128 | 1 banding 1.206 | 50.000× | 1 banding 4.727.517 |
| chain_8 | 10× | 96,653% | 26,01 | 46,6% | 9,6% | 0,25× | 1 banding 95 | 1 banding 913 | 50.000× | 1 banding 111.315 |
| chain_10 | 10× | 96,655% | 15,99 | 89,0% | 15,3% | 0,35× | 1 banding 174 | 1 banding 1.162 | 50.000× | 1 banding 1.017.128 |
| chainmax_8 | 100× | 96,674% | 8,68 | 46,8% | 18,5% | 0,625× | 1 banding 71 | 1 banding 1.927 | 100.000× | 1 banding 35.586 |
| chainmax_10 | 100× | 96,680% | 6,75 | 66,1% | 18,9% | 0,48× | 1 banding 81 | 1 banding 2.125 | 100.000× | 1 banding 99.571 |

"Kemenangan khas" adalah median kemenangan di ronde yang menang, dalam kelipatan harga mode.

Perubahan 2026-11-30 sesudah tabel di atas (pengguna: "iya lakukan"): nilai puncak dua mode
bonus 8 angka diturunkan karena terlalu sering terpotong batas kemenangan. chain_8 sekarang
0,5 · 2,5 · 6,8 · 34 · 400 · 1.250 (RTP 96,639%, std 26,0; puncak terpotong di 10% rondenya,
tadinya 20%). chainmax_8 sekarang 10 · 29 · 60 · 215 · 740 · 2.500 (RTP 96,656%, std 8,6, balik
modal 17,5%; terpotong di 23%, tadinya 58%). Baris keduanya di tabel di atas belum diperbarui
untuk kolom lain; `design_tables.py --check` mencetak angka terkini. Semua pemeriksaan diulang:
dua hitungan pasti sepakat di 20 mode, 0 kelas risiko gagal, buku cocok.

Yang tidak tercapai atau perlu diketahui:
- calm_10 balik modal 23,4% (tingkat lain di 10 angka: Bold 27%, Wild 21%). Calm 10 angka dipilih
  menang di 80% ronde; dengan itu balik modalnya tidak bisa lebih tinggi.
- Yolo 8 dan 10 angka mencapai 50.000×; Yolo 6 angka 20.000×, 4 angka 2.500×.
- Banyak kemenangan di bawah harga di Calm (36% sampai 60% ronde) dan di mode bonus (28% sampai
  74%). Frontend menampilkannya tanpa perayaan.
- Bentuk beberapa tabel tidak mulus (wild_10: 0,8 · 1 · 1,2 · 1,4 lalu melompat), harga dari syarat rasa.

Verifikasi 2026-11-30:
- **Dua hitungan pasti yang ditulis terpisah** memberi RTP yang sama di 20 mode (selisih terbesar
  1,1 × 10⁻¹³): bobot kelas di tabel lookup (`game_calculations.py`), dan rantai Markov bola demi
  bola dengan peluang sungguhan (`exact_check.py`, hanya memakai aturan di `readme.txt`).
- `verify_books.py`: buku dan tabel lookup cocok di 20 mode, pola tiap buku mengikuti aturan bola
  tambahan, kemenangan tiap buku dihitung ulang, semua papan berbeda.
- `math_audit.py`: uji kritis lolos, 0 kelas risiko gagal, taruhan dasar terbesar tetap $500.
  Batasnya masih bacaan 2026-11-12: baca ulang halaman Engine sebelum unggah.
- Undian sungguhan 20 juta ronde per mode (yolo_10: 40 juta): calm_4 96,62% (pasti 96,62%), calm_10
  96,46% (96,59%), bold_6 96,79% (96,60%), wild_8 96,73% (96,64%), yolo_10 98,36% (96,55%; galat
  baku 0,86), chain_8 97,35% (96,65%; 0,58), chain_10 95,86% (96,66%; 0,36), chainmax_8 96,70%
  (96,67%). yolo_10 dan chain_10 sekitar 2 galat baku dari nilai pastinya, ke arah berlawanan.
  Karena dua hitungan pasti sepakat, ini dibaca sebagai derau sampel dari ekor yang berat.
- `math_profile.py` terhadap `math_targets.json` (ditulis dari hasil ukur ini): semua terpenuhi.
- `design_tables.py --check` mencetak semua tabel; `--optimise` mencarinya terhadap TARGETS.
- Server game lokal 2026-11-30: 16 mode 1× dan chain_8, chain_10 dimainkan lewat layar game; mode
  yang dikirim benar dan setiap buku lolos pemeriksaan frontend.

Sudah disesuaikan: `readme.txt` (tabel chain_8 dan chainmax_8 diperbarui 2026-12-01), `math_targets.json`,
frontend dan server game lokal. Belum: unggah ke Studio.

## Apa yang berubah di v3, dan mengapa

Keputusan pengguna 2026-11-28 ("Rombak burst konsep dan atasi Limited depth", pilihan "Math v3:
fitur dalam ronde"). Di v2 ronde biasa terlihat seperti keno polos: yang membedakan hanya
tangga rentetan. v3 memberi setiap ronde dua hal yang terlihat dan satu babak kedua:

1. **Bola tambahan.** Bila rantai masih hidup setelah bola terakhir (rentetan 1 atau lebih), satu
   bola lagi ditarik. Selama bola itu kena atau lucky ball, bola berikutnya menyusul. Bola tambahan
   pertama yang meleset mengakhiri ronde. Paling banyak 5. Berlaku di semua mode. Ini pola video
   keno klasik (pemicu bola terakhir, bola ekstra otomatis; lihat `reports/Depth gameplay keno.md`)
   dan tidak melanggar aturan Engine: buku yang memutuskan, bukan pemain.
2. **Lucky number membawa pengali.** Setiap lucky number menampilkan ×2, ×3, ×5 atau ×10 di
   ubinnya (peluang 10 : 6 : 3 : 1). Nilai lucky ball yang tertarik dijumlah menjadi pengali lucky.
   Lucky ball tidak lagi menambah tingkat meter; ia tetap tidak memutus rentetan.
3. **Kemenangan = bayaran jumlah kena × pengali rentetan × pengali lucky.** Tangga rentetan tidak
   berubah (×1, ×2, ×3, ×5, ×10, ×15, ×25) dan sekarang hanya mengikuti rentetan terbaik.
4. **Kemenangan tertinggi per mode.** Hasil kali dua pengali punya ekor yang sangat jarang (tanpa
   batas: 1 banding miliaran). Jadi setiap mode punya kemenangan tertinggi yang tercapai lebih
   sering dari 1 banding 7 juta ronde; ronde yang akan menang lebih besar dibayar sebesar itu.

Yang tetap: papan 40, 3/4/5/6/8/10 angka, Calm/Bold/Wild seharga 1× dengan 10 tarikan, Chain 10×
dan Chain Max 100× dengan 10 angka dan 12 tarikan (meleset menurunkan rentetan satu), lucky round
1 dari 5, 20 mode, RTP di batas atas pita Engine, sasaran volatilitas yang disetujui untuk v2.

## Target dan hasil

Semua angka pasti (jumlah atas seluruh urutan tarikan dan nilai lucky), 2026-11-28. Std dalam
taruhan mode. "Sasaran std" adalah sasaran yang disetujui pengguna untuk v2 dan dipakai lagi.

| Mode | Harga | RTP | Std dev | Sasaran std | Ada kemenangan | Menang ≥ harga | Kemenangan tertinggi | Peluangnya |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calm_3 | 1× | 96,600% | 1,94 | 2,0 | 58,9% | 21,1% | 150× | 1 banding 4.103.656 |
| calm_4 | 1× | 96,598% | 2,43 | 2,5 | 70,0% | 21,8% | 400× | 1 banding 6.904.255 |
| calm_5 | 1× | 96,544% | 3,01 | 3,0 | 78,3% | 23,2% | 1.000× | 1 banding 2.532.958 |
| calm_6 | 1× | 96,604% | 3,54 | 3,5 | 48,1% | 26,7% | 1.500× | 1 banding 6.878.874 |
| calm_8 | 1× | 96,540% | 3,93 | 4,0 | 66,6% | 30,0% | 1.500× | 1 banding 3.008.854 |
| calm_10 | 1× | 96,661% | 4,59 | 4,5 | 50,5% | 24,9% | 1.500× | 1 banding 2.341.157 |
| bold_3 | 1× | 96,659% | 3,93 | 4,0 | 15,2% | 15,2% | 300× | 1 banding 6.286.101 |
| bold_4 | 1× | 96,651% | 5,27 | 5,5 | 26,1% | 14,1% | 1.000× | 1 banding 6.904.255 |
| bold_5 | 1× | 96,557% | 7,32 | 7,0 | 37,3% | 22,1% | 2.500× | 1 banding 2.036.334 |
| bold_6 | 1× | 96,567% | 8,51 | 8,5 | 48,1% | 18,6% | 5.000× | 1 banding 2.547.785 |
| bold_8 | 1× | 96,640% | 9,99 | 10,0 | 32,8% | 15,2% | 5.000× | 1 banding 3.393.926 |
| bold_10 | 1× | 96,526% | 12,47 | 12,0 | 22,3% | 11,3% | 5.000× | 1 banding 1.895.691 |
| wild_3 | 1× | 96,568% | 9,33 | 8,0 | 15,2% | 7,4% | 500× | 1 banding 33.375 |
| wild_4 | 1× | 96,644% | 11,68 | 12,0 | 26,1% | 14,1% | 2.500× | 1 banding 3.526.097 |
| wild_5 | 1× | 96,613% | 22,10 | 20,0 | 37,3% | 12,3% | 10.000× | 1 banding 2.532.958 |
| wild_6 | 1× | 96,616% | 23,76 | 24,0 | 48,1% | 15,3% | 15.000× | 1 banding 2.547.785 |
| wild_8 | 1× | 96,679% | 37,15 | 37,0 | 32,8% | 12,7% | 30.000× | 1 banding 5.789.953 |
| wild_10 | 1× | 96,678% | 51,93 | 52,0 | 22,3% | 6,8% | 30.000× | 1 banding 2.213.849 |
| chain_10 | 10× | 96,605% | 16,11 | 16,0 | 89,0% | 14,6% | 50.000× | 1 banding 1.017.128 |
| chainmax_10 | 100× | 96,607% | 7,00 | 7,0 | 66,1% | 17,2% | 100.000× | 1 banding 237.100 |

Bola tambahan muncul di 7,9% ronde (3 angka), 10,8% (4), 12,0% (5), 16,1% (6), 21,2% (8), 24,2%
(10), 32,8% di Chain dan 35,5% di Chain Max (diukur `verify_books.py`).

Yang meleset dari sasaran atau memburuk dibanding v2, dan belum diputuskan pengguna:

- **wild_3 std 9,33** (sasaran 8): dengan dua nilai bayaran saja tidak ada tabel bulat yang lebih
  dekat di dalam jendela RTP. wild_5 22,10 (sasaran 20).
- **"Menang ≥ harga" turun.** Calm 21% sampai 30% (v2: 25% sampai 37%), Bold 11% sampai 22%,
  Wild 7% sampai 15%. Sebabnya, dua pengali sekarang membawa lebih banyak RTP, jadi bayaran
  dasar lebih kecil. Ini harga dari fitur yang diminta; Calm terasa kurang "sering balik modal".
- **Puncak Calm, Bold, Wild lebih rendah dari v2**: Calm 1.500× (v2 2.500×), Bold 5.000×
  (10.000×), Wild 30.000× (50.000×). Batas yang lebih tinggi tercapai lebih jarang dari 1 banding
  7 juta. Chain tetap 50.000×, Chain Max tetap 100.000×.
- Tidak ada mode 1× yang puncaknya di bawah 100×; yang terendah calm_3 150×.

## Anggaran

RTP sebuah mode = Σ P(kelas) × min(kemenangan tertinggi, bayaran[kena] × pengali rentetan ×
pengali lucky) ÷ harga. Sebuah kelas adalah semua ronde dengan jumlah lucky number, jumlah kena,
rentetan terbaik dan nilai lucky ball yang sama. Tidak ada pembobotan ulang: bobot kelas adalah
jumlah urutan tarikan nyata yang menghasilkannya.

Tabel dicari dengan `design_tables.py --search`: bentuk tabel v2 dibengkokkan sampai std mengenai
sasaran, diskalakan ke RTP 96,6%, kemenangan tertinggi dipilih, lalu nilainya dibulatkan di dalam
jendela 96,52% sampai 96,68%. `design_tables.py --check` mencetak ke-20 tabel dengan angkanya.
Angka aturan ada di `rules.py` (dipakai game dan alat desain).

## Di mana varians berada

Di hasil kali tiga hal: ekor jumlah kena, tangga rentetan (sampai ×25) dan pengali lucky (sampai
×30 di lucky round atau Chain Max). Bola tambahan menambah kena dan memperpanjang rentetan justru
pada ronde yang sudah baik, jadi ia memperpanjang ekor yang sama. Kemenangan tertinggi per mode
memotong ekor itu di titik yang masih tercapai.

## Batasan Engine

- Uji kritis: semua lolos (harga termurah 1×, std ≥ 0,6, RTP 96,53% sampai 96,68%, 20 mode,
  paling banyak 101.760 buku per mode).
- Kelas risiko: 0 gagal. Batas taruhan dasar terbesar tetap $500 (mode 100× dan max win 100.000×).
- Bayaran semua kelipatan 0,1×.
- Batas `math_audit.py` dibaca dari halaman math-verification 2026-11-12. **Belum dibaca ulang
  untuk v3** (lebih dari dua minggu): baca ulang sebelum unggah.

## Verifikasi (2026-11-28)

- `verify_books.py`: buku dan tabel lookup cocok di 20 mode; angka tiap buku menunjukkan polanya;
  pola tiap buku mengikuti aturan bola tambahan; kemenangan tiap buku dihitung ulang dari pola dan
  nilai lucky dengan aturan yang ditulis ulang terpisah; lucky round membawa 1/5 bobot; setiap mode
  mencapai kemenangan tertingginya; semua papan berbeda.
- Undian sungguhan (angka acak, urutan acak, nilai lucky acak, lucky round 1 dari 5, bola tambahan;
  2 sampai 3 juta ronde): calm_3 96,46% (pasti 96,60%), calm_10 96,69% (96,66%), bold_6 96,46%
  (96,57%), wild_5 96,46% (96,61%), chain_10 97,75% (96,61%; galat baku 1,14), chainmax_10 96,65%
  (96,61%). Semua dalam sekitar 1 galat baku. Belum diulang dengan 40 juta ronde.
- `math_audit.py`: uji kritis lolos, 0 kelas risiko gagal.
- Uji format SDK (`utils.rgs_verification`): berjalan; peringatan ETL-nya untuk dua mode premium
  salah hitung seperti di v2 (tidak dibagi harga mode).
- `math_profile.py` terhadap `math_targets.json`: semua terpenuhi. Catatan jujur: rentang std di
  berkas itu ditulis dari hasil ukur v3 (±10%), jadi ia menjaga dari perubahan tak sengaja, bukan
  bukti sasaran desain tercapai. Sasaran desain ada di tabel di atas.
- Bobot: di mode yang jumlah bobot pastinya melewati uint64, bobot diskalakan dan dibulatkan
  (tidak pernah ke nol). Pergeseran RTP di bawah 1 bagian dalam 10¹².
- Server game lokal: frontend memeriksa setiap buku yang dimainkan terhadap aturannya sendiri
  (`check` di `bookEventHandlerMap.ts`); pada ronde uji 2026-11-28 tidak ada yang berbeda.

## Buku

Setiap kelas diterbitkan sama banyaknya, tiap salinan dengan urutan tarikan dari kelas itu
(diambil dengan peluang aslinya di dalam kelas) dan angkanya sendiri: 100.100 sampai 101.760 buku
per mode, semuanya papan berbeda. Event `draw` bertambah `extra`, `kilauValues` dan
`luckyMultiplier`; lihat `readme.txt`.

## Keputusan dan pertanyaan terbuka

Keputusan pengguna yang berlaku:
- 2026-11-25 sampai 2026-11-27: lihat riwayat v2 di tag `keno-chain-math-v2` (keno dengan pengali
  rentetan, RTP batas atas, dua mode premium di 10 angka, lucky number dan lucky round, tiga
  tingkat × enam ukuran, sasaran std).
- 2026-11-28: math v3 dengan fitur dalam ronde (bola tambahan saat rantai hidup, lucky number
  berpengali ×2 sampai ×10).

Pilihan perancang yang belum disetujui pengguna:
- Nilai lucky dijumlah, bukan dikalikan (lebih jinak; ×10 + ×10 + ×10 = ×30, bukan ×1.000).
- Peluang nilai lucky 10 : 6 : 3 : 1.
- Paling banyak 5 bola tambahan, dan aturan yang sama di Chain dan Chain Max.
- Lucky ball tidak lagi menambah tingkat meter.
- Kemenangan tertinggi per mode dan ambang 1 banding 7 juta.
- Tiga hal yang memburuk di atas ("Menang ≥ harga", puncak Calm/Bold/Wild, wild_3).
