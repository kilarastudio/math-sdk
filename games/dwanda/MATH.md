# Fang & Flame: desain math

Status: **math v2**, disimulasikan 2026-12-10: 200.000 ronde per mode spin dan 100.000 per mode
beli, termasuk dua sampel ekor (≥ 2.000× dan ≥ 10.000×). Belum diunggah ke Studio. Nama game
Fang & Flame sejak 11 Des 2026 (dulu Dwanda, lalu Phoenix Dragon sejak 10 Des 2026; keputusan
pengguna); id kode tetap `dwanda`. Versi sebelumnya
(25 Nov 2026, max win 25.000×, satu jenis The Duel) dirangkum di bagian "Yang berubah dari versi
25 Nov".

Aturan lengkap ada di `readme.txt`. Target yang dibaca mesin ada di `math_targets.json`.

## Ide dalam angka

Cluster pays 7×7 dengan tumble. Simbol terbagi dua sisi: phoenix (P1–P4, hangat) dan naga
(D1–D4, dingin), membayar sama per peringkat. Yang khas adalah **wilayah**:

- Cluster yang menang menandai selnya untuk sisinya.
- Sel yang sudah ditandai sisi lawan menjadi **sel Clash** ×2. Sel Clash yang dimenangkan lagi
  (sisi mana pun) berlipat dua, sampai ×1.024.
- Cluster dibayar × **jumlah** sel Clash di bawahnya.
- **The Duel** (free spins): wilayah bertahan sepanjang fitur, dan tanda cluster yang menang juga
  menjalar ke sel di sebelahnya. Di sinilah dua sisi benar-benar bertemu.
- **Tiga tingkat The Duel menurut jumlah scatter**: makin banyak scatter, makin jauh perang sudah
  berjalan saat fitur dimulai (tabel di bawah).

Multiplier tumbuh di garis depan tempat dua sisi bertemu, bukan di sel acak. Pasar saat keputusan
10 Des (Engine Insights, rilis baru teratas 6–8 Des 2026): 15 dari 20 berlabel Extreme, max win
paling sering 50.000× (8) dan 25.000× (7), bonus 3 tingkat menurut scatter di 6 game teratas.

## Aturan yang menggerakkan math

- Papan 7×7, cluster 5+ simbol sama bersentuhan sisi, tumble sampai papan berhenti membayar.
- Paytable 5 / 6–8 / 9–12 / 13+: peringkat 1 membayar 5 / 13 / 32 / 80, peringkat 4 membayar
  0,4 / 1 / 3,2 / 8.
- 3+ scatter → The Duel, 10 spin di semua tingkat; 3+ scatter di The Duel menambah 5.
- Reel base 198 stop (14/20/28/36 stop per peringkat per sisi, scatter 2-2-1-1-1-1-1); reel The
  Duel 199 stop dengan simbol lebih bertumpuk (`clump` 2,0 lawan 1,35) dan scatter 3-3-3-3-2-2-2.
  Reel tidak berubah dari versi 25 Nov.
- Batas menang 45.000× di semua mode.

### Tiga tingkat The Duel

| Scatter | Tingkat | Wilayah saat The Duel dimulai | Rata-rata (tanpa paksaan) | Mode beli |
| --- | --- | --- | --- | --- |
| 3 | The Duel | Kosong | 160,9× (1,2 juta sesi) | bonus 160× |
| 4 | Blaze | 5 sel Clash ×4 di sel acak | 242,5× (600.000 sesi) | blaze 250× |
| 5+ | Eclipse | Wilayah sudah terbagi: reel 1–3 phoenix, reel 5–7 naga, reel tengah garis depan 7 sel Clash ×4 dengan sel tengahnya ×8 | 466,9× (150.000 sesi) | eclipse 500× |

Mode beli adalah tingkatnya: papan pembuka memperlihatkan tepat 3, 4 atau 5 scatter, dan isinya
sama dengan yang didapat alami dari jumlah scatter itu.

Alasan isi tiap tingkat:

- **Blaze** tidak diubah dari mode beli 25 Nov (5 sel Clash ×4 acak): nilainya sudah tepat di 250×
  dan artinya sudah "The Duel yang dimulai dengan sel Clash".
- **Eclipse** dulu "9 sel Clash ×8 acak", yang hanya Blaze yang lebih besar. Sekarang benar-benar
  "wilayah sudah terbagi": separuh kiri milik phoenix, separuh kanan milik naga, dan garis depan
  di reel tengah. Ini memperlihatkan pembeda game (dua warna yang merebut papan) sejak spin
  pertama, cocok dengan phoenix di kiri dan naga di kanan papan, dan setiap cluster yang menang di
  wilayah lawan langsung membuat sel Clash baru.
- **Nilai garis depan** dipilih dari pengukuran tanpa paksaan (150.000–300.000 sesi per pilihan)
  supaya harga 500× tetap berlaku: semua ×2 → harga 311×; semua ×4 → 427×; ×4 dengan sel tengah
  ×8 → 483×; ×4 dengan dua sel ×8 → 523×; ×4 dengan tiga sel tengah ×8 → 577×; semua ×8 → 653×.
  Yang dipakai: ×4 dengan sel tengah ×8 (paling dekat ke 500× dengan pola yang paling sederhana).
- **Semua tingkat 10 spin** (dulu 10/12/15 menurut scatter), supaya tingkat hanya berbeda di satu
  hal, yaitu wilayah awal, dan mode beli sama persis dengan tingkat alaminya. Bentuk yang sama
  dipakai Safe Job.

## Target dan terukur

Diukur dari lookup table terbitan, 2026-12-10.

| Angka | Target | Alasan / sumber | Terukur |
| --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine | 96,698% di kelima mode |
| Hit rate base | 29–34% | Angka reel tanpa paksaan: 31,0% | 31,3% |
| The Duel muncul | 1 dari 295–345 | Angka reel: 1 dari 322,9 (6 juta spin) | 1 dari 321,4 |
| Rata-rata menang The Duel | 150–195× | Campuran tiga tingkat | 172,0× |
| RTP base / The Duel | 40–46% / 52–59% porsi | Patokan 59/38 sampai 75/25; fitur di sini lebih berat | 43,2% / 53,5% (porsi 55,3%) |
| Std dev base | 20–58 | Volatil sangat tinggi, di bawah batas Engine 60 | 40,4 (dulu 33,0) |
| Max win dan peluangnya | 45.000×, 1 dari 1–10 juta | Keputusan 10 Des; pedoman Engine | 45.000×, 1 dari 9.500.000 |
| Menang di bawah taruhan (dari semua hit) | ≤ 50%, dilaporkan | Tidak ada batas resmi | 45,4% |
| ETL > 40×, base | < 0,9 | Batas risiko Engine | 0,515 |
| Beli bonus: balik modal / median / di bawah 10% harga | ≥ 20% / ≥ 0,31× / ≤ 24% | Sesi tanpa paksaan | 22,2% / 0,34× / 21,7% |
| Beli blaze: sama | ≥ 20% / ≥ 0,36× / ≤ 17% | sama | 22,4% / 0,39× / 14,2% |
| Beli eclipse: sama | ≥ 21% / ≥ 0,40× / ≤ 12% | Target dari Eclipse lama | 22,5% / 0,41× / **12,4% (meleset)** |

Satu target meleset: pembelian eclipse yang kembali di bawah sepersepuluh harga 12,4% lawan batas
12%. Batas itu diukur 25 Nov dari Eclipse lama (9,8% tanpa paksaan); tingkat yang baru memberi
12,7% tanpa paksaan, jadi angkanya memang sifat tingkat ini, bukan hasil pembobotan. Target di
`math_targets.json` tidak diubah; batas baru (usul ≤ 14%) menunggu pengguna.

Label volatilitas Studio (sasaran: Extreme) baru terlihat setelah diunggah; ambangnya tidak
dipublikasikan. Std dev base 40,4, di atas Safe Job (35,1) dan Floppy Lop.

## Anggaran

- Spin base tanpa The Duel: menang 1 dari 3,22, rata-rata 1,39× → 0,432.
- The Duel: 172,2× ÷ 321,4 → 0,535. Jumlah: 0,432 + 0,535 = 0,967.
- Pemicu alami (6 juta spin, 18.584 pemicu): 95,5% tiga scatter, 4,4% empat, 0,11% lima. Di
  lookup table base: The Duel 1 dari 336, Blaze 1 dari 7.555, Eclipse 1 dari 279.438 spin
  (porsi 95,6% / 4,25% / 0,115%).
- Tumble kadang menjatuhkan scatter tambahan sebelum pemicu dihitung, jadi bobot scatter saat
  papan pemicu dibuka tetap 96.113 / 3.792 / 95 (diselesaikan 25 Nov; reel base tidak berubah).
- Bonus: 161,5× ÷ 0,967 = 167,0× → harga 160× (−4,2% pada rata-rata).
- Blaze: 245,5× ÷ 0,967 = 253,8× → harga 250× (−1,5%).
- Eclipse: 461,4× ÷ 0,967 = 477,1× → harga 500× (+4,8%).
- Ante 3×: The Duel 1 dari 69,6 (4,6× lebih sering).

## Max win 45.000× dan angkat ekor

Tanpa paksaan, reel mencapai 45.000× lebih jarang daripada yang diminta: The Duel 1 dari 75.000
sesi, Blaze 1 dari 40.000, Eclipse sekitar 1 dari 17.000. Dengan The Duel 1 dari 313 spin, base
mencapai max win **1 dari 20,7 juta** spin; batasnya 1 dari 10 juta.

Karena itu, **hanya di mode spin (base dan ante)**, ronde The Duel dari 10.000× ke atas diberi
bobot × (menang ÷ 10.000)^0,535 (`config.tail_lift`, diselesaikan di `game_weights.py`): ×1,00 di
10.000×, ×1,63 di 25.000×, ×2,24 di 45.000×. Pangkatnya diselesaikan supaya base mencapai max win
tepat 1 dari 9.500.000. Biayanya dibayar frekuensi The Duel: 1 dari 321,4 (tanpa angkat 1 dari
313,0; angka reel 1 dari 322,9). Angkatnya mulus, jadi tidak ada celah dan max win tidak
"ditaruh": di base, max win 1 dari 9,5 juta lawan seluruh rentang 22.500–45.000× di bawahnya
1 dari 1,96 juta.

Mode beli tidak diangkat: bobotnya mengikuti reel, dan max win-nya memang tercapai alami.

Tidak ada ronde yang dipaksa ke max win. Buku ekor datang dari dua sampel dengan penolakan:
`freegame_tail` (≥ 2.000× di base dan bonus, ≥ 4.000× di blaze, ≥ 6.000× di eclipse) dan
`freegame_peak` (≥ 10.000× di semua mode), masing-masing dengan bobot = diterima ÷ dicoba. Buku
tepat 45.000×: base 20, bonus 29, blaze 27, eclipse 37.

## Mode

| Mode | Harga | Yang berubah bagi pemain | RTP | Balik modal | Median | Di bawah 10% harga | Max win |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | 1× | Permainan normal | 96,698% | 17,1% | 0 | — | 1 dari 9.500.000 |
| ante | 3× | The Duel sekitar 4,6× lebih sering | 96,698% | 4,2% | 0 | — | 1 dari 2.057.115 |
| bonus | 160× | Langsung The Duel (3 scatter) | 96,698% | 22,2% | 0,34× harga | 21,7% | 1 dari 60.786 |
| blaze | 250× | Langsung Blaze (4 scatter) | 96,698% | 22,4% | 0,39× harga | 14,2% | 1 dari 46.961 |
| eclipse | 500× | Langsung Eclipse (5 scatter) | 96,698% | 22,5% | 0,41× harga | 12,4% | 1 dari 17.012 |

Tangga mode tidak berubah (1 / 3 / 160 / 250 / 500). Buku mode ante sama dengan buku mode base;
yang berbeda hanya bobotnya.

## Di mana varians tinggal

Di garis depan wilayah selama The Duel. Sesi tanpa paksaan memainkan rata-rata 11,5 spin dengan
8,3 cascade menang di semua tingkat. Sel Clash di akhir sesi: The Duel 27,3; Blaze 29,5 (24,5
dibuat + 5 awal); Eclipse 37,0 (30,0 dibuat + 7 awal). Sel Clash terbesar di akhir sesi The Duel
(1,2 juta sesi): ×8 26,5%, ×16 22,2%, ×32 13,2%, ×64 6,5%, ×128 2,9%, ×256 1,2%, ×512 0,5%,
×1.024 0,3%. Di Blaze ×1.024 tercapai di 0,7% sesi, di Eclipse sekitar 1,6%. Karena cluster
dibayar × jumlah sel Clash di bawahnya, cluster besar yang menutup garis depan membawa ekor.

Di base, 9,7% kemenangan sempat membuat sel Clash (teaser): dua sisi bertemu di cascade yang sama.

Ekor mode base, tanpa celah:

| Rentang menang | Peluang | Porsi RTP |
| --- | --- | --- |
| 500–1.000× | 1 dari 8.624 | 8,2% |
| 1.000–2.000× | 1 dari 22.033 | 6,4% |
| 2.000–5.000× | 1 dari 56.196 | 5,4% |
| 5.000–10.000× | 1 dari 254.309 | 2,8% |
| 10.000–25.000× | 1 dari 519.143 | 3,0% |
| 25.000–45.000× (di bawah max) | 1 dari 2.687.779 | 1,2% |
| tepat 45.000× | 1 dari 9.500.000 | 0,5% |

## Batasan Engine

Diukur dengan `math_audit.py` (batas dibaca 5 Des 2026).

- Tes kritis: semua lolos (mode termurah 1×, std dev base 40,4, RTP 96,698% di semua mode, max win
  45.000×, harga tertinggi 500×, 5 mode).
- Kelas risiko: **0 dari 6 gagal**. Std dev tertinggi 40,4 dari 60; CVaR tertinggi 452 dari 700;
  ETL > 40× tertinggi 0,690 (ante) dari 0,9, jumlah ETL tertinggi 0,760 dari 1,5; peluang
  ≥ 10.000× tertinggi 0,29% (eclipse) dari 1%; ≥ 25.000× 0,04% dari 0,5%; max win 45.000× dari
  100.000×; harga 500× dari 5.000×.
- Batas setelah penalti: eksposur $50 juta, biaya taruhan $500.000; taruhan dasar terbesar $1.000,
  jadi template $1.000 terpakai penuh.
- Tes format SDK: hash buku dan payout cocok di kelima mode.
- Catatan audit: mode beli berisi 99.995 buku, 5 di bawah pedoman 100.000–1.000.000 (pembulatan
  kuota sampel oleh SDK); base dan ante 199.983.
- Aturan diputar ulang terpisah dari kode game (`verify_books.py`, pencarian cluster sendiri,
  wilayah diputar ulang menang demi menang, wilayah awal tiap tingkat dicek terhadap jumlah
  scatter). Pemeriksa diuji dengan tiga aturan yang sengaja disalahkan (garis depan Eclipse
  semuanya ×4; sel awal Blaze ×8; 12 spin) dan menangkap ketiganya. Pemeriksaan penuh: 699.951
  buku di kelima mode, semuanya mengikuti `readme.txt`.

## Yang berubah dari versi 25 Nov

| Hal | 25 Nov 2026 | 10 Des 2026 (math v2) |
| --- | --- | --- |
| Nama | Dwanda | Fang & Flame sejak 11 Des (id kode tetap `dwanda`) |
| Max win | 25.000×, base 1 dari 3,9 juta | 45.000×, base 1 dari 9,5 juta |
| Std dev base | 33,0 | 40,4 |
| Scatter 3 / 4 / 5 | 10 / 12 / 15 spin, The Duel yang sama | 10 spin; tingkat The Duel / Blaze / Eclipse |
| Blaze | hanya mode beli, papan 3 scatter | tingkat 4 scatter, alami dan beli; isinya sama (5 sel Clash ×4) |
| Eclipse | hanya mode beli, 9 sel Clash ×8 acak | tingkat 5 scatter: wilayah terbagi, garis depan 7 sel Clash ×4 (tengah ×8) |
| Harga mode | 1 / 3 / 160 / 250 / 500 | sama |
| Bobot | alami seluruhnya | alami; mode spin ditambah angkat ekor dari 10.000× |
| Sampel ekor | `freegame_tail` | `freegame_tail` dan `freegame_peak` (≥ 10.000×) |
| The Duel muncul | 1 dari 313,0 | 1 dari 321,4 |

Yang berubah bagi frontend (buku):

- Event `territory` dengan `reason: "start"` sekarang dikirim di **setiap** The Duel (dulu hanya
  di blaze dan eclipse yang dibeli), tepat setelah `freeSpinTrigger` dan sebelum `updateFreeSpin`
  pertama, dan membawa field baru **`tier`**: `"duel"`, `"blaze"` atau `"eclipse"`.
- Di tingkat eclipse, `marks` pada event itu berisi wilayah phoenix (1) dan naga (2), bukan hanya
  sel Clash (3); frontend harus menggambar wilayah awal dari event ini.
- `freeSpinTrigger.totalFs` selalu 10. Papan pembuka mode beli memperlihatkan 3 (bonus),
  4 (blaze) atau 5 (eclipse) scatter; dulu selalu 3.
- Blaze dan Eclipse sekarang juga muncul di mode base dan ante, jadi layar masuk tiap tingkat
  dibutuhkan di semua mode.
- Max win 45.000× di `config_fe_dwanda.json`.

## Keputusan dan pertanyaan terbuka

Keputusan pengguna: 17 Nov 2026, cluster pays 7×7 dengan tumble dan wilayah dua sisi. 10 Des 2026:
max win 45.000× (tidak lebih jarang dari 1 dalam 10 juta), papan tetap 7×7,
bonus 3 tingkat menurut scatter dengan blaze dan eclipse tetap sebagai mode beli.

Pilihan lead 25 Nov yang masih berlaku: multiplier = jumlah sel Clash di bawah cluster; jalaran
di The Duel; harga mengikuti nilai; bobot alami, bukan optimizer Rust; reel dari tumpukan simbol
berjumlah pasti (`reels/make_reels.py`).

Pilihan lead 10 Des yang menunggu persetujuan pengguna:

1. **Isi Eclipse**: wilayah terbagi kiri phoenix / kanan naga, garis depan di reel tengah, 7 sel
   Clash ×4 dengan sel tengah ×8.
2. **Semua tingkat 10 spin** (dulu 10/12/15). Scatter ke-4 dan ke-5 sekarang memberi wilayah
   awal, bukan spin tambahan.
3. **Angkat ekor di mode spin** supaya max win 1 dari 9,5 juta. Tanpa itu 1 dari 20,7 juta.
   Akibatnya ronde ≥ 10.000× di base dan ante sampai 2,24 kali lebih sering daripada yang diberi
   reel, sedangkan mode beli mengikuti reel. Pilihan lain: mengubah aturan supaya ekor alami
   lebih tebal (misalnya lebih banyak spin atau retrigger lebih besar), yang juga menggeser
   harga semua mode beli.
4. **Blaze tidak diubah** (5 sel Clash ×4 acak).
5. **Event `territory` "start" di setiap The Duel dengan field `tier`.**

Risiko yang diterima atau masih terbuka:

1. **Eclipse sangat jarang secara alami**: 1 dari 279.438 spin base (Blaze 1 dari 7.555). Ini
   angka reel (0,11% pemicu berisi 5 scatter), sama dengan Safe Job. Membuatnya lebih sering
   berarti mengubah scatter di reel base dan frekuensi The Duel.
2. **Harga bonus dan eclipse 4–5% dari nilai alaminya** (bonus 167,0× dijual 160×, eclipse 477,1×
   dijual 500×); selisihnya ditutup kemiringan bobot yang mulus. Harga yang lebih dekat: 165× dan
   475×, tetapi tangga mode diminta tetap.
3. **Bonus 160×**, di atas 100× yang lazim (tidak berubah dari 25 Nov).
4. **Pembelian eclipse di bawah sepersepuluh harga 12,4%**, di atas target 12% (lihat atas).
5. **Label Extreme belum pasti** sampai diunggah ke Studio.
6. **Mode beli 99.995 buku**, 5 di bawah pedoman 100.000.
7. Belum diunggah ke Studio. Frontend grey box (26 Nov) belum mengikuti perubahan buku di atas.
