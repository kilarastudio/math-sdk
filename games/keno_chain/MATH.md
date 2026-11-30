# Keno Chain: desain math

Status: **math v3**, dibangun dan dihitung pasti 2026-11-28. **Belum diunggah ke Studio dan belum
diberi tag git.** Menggantikan v2 (tag `keno-chain-math-v2`, diunggah 2026-11-27), yang ditolak
reviewer Engine pada 2026-11-28 dengan tag "Weak Burst concept" dan "Limited gameplay depth".

Riwayat: v1 = tag `keno-chain-math-v1` (Low dan High). v2 = tag `keno-chain-math-v2` (Calm, Bold,
Wild × 3, 4, 5, 6, 8, 10 angka; lucky ball menambah satu tingkat meter).

Nama untuk pemain: lucky number, lucky ball, lucky round. Di kode dan di buku namanya masih
`kilau` (`kilau`, `kilauValues`, `kilauRound`, `kilauHits`).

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

Sudah disesuaikan: `readme.txt`, `math_targets.json`, frontend dan server game lokal.
Belum: unggah ke Studio, tag git.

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
