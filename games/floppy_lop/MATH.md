# Floppy Lop: desain math (kelinci bernomor, 5×5, 15 line)

Status: **dibangun dan diukur di SDK, 2026-12-02.** 300.000 buku per mode putar (base,
pillow_hunt, flop_spin), 200.000 per mode beli, ditambah 4.000.000 spin base tanpa paksaan
(`run.py --natural`). Bobot alami (`game_weights.py`). Semua 1.500.000 buku lolos
`verify_books.py`. Di-commit 2026-12-02 (math-sdk e9d4171); frontend sudah mengikuti.
**Siap upload 2026-12-05:** publish files dicek ulang (books cocok dengan lookup table, semua
menang kelipatan 0,1×, tak ada bobot nol), 7/7 uji kritis lulus, 0/6 kelas risiko gagal, bet
maks $500, semua target `math_targets.json` tercapai; batas Engine dibaca ulang live hari itu,
tidak berubah. Di-upload ke Studio 2026-12-05 sebagai Math Version 1 (Ready, template 500max_1cent, 6/6 risiko lulus).
**Bobot v2, 2026-12-05:** buku max win di mode putar tidak lagi dikali 0,75 (`max_scale` 1,0), supaya
peluang 50.000× punya margin terhadap pedoman 1 dari 10 juta; buku tidak berubah, hanya lookup
table ketiga mode putar.
**Buku v2, 2026-12-05:** tiga mode putar disimulasi ulang dengan sampel ekor mulai 500× (kuota 12%,
sebelumnya mulai 2.000× dengan kuota 3%): di base 27.021 buku di 500–2.000× (sebelumnya 722), 9.940 buku
di 2.000×+ dan 46 buku max win. 900.000 buku baru lolos `verify_books.py`; semua target tercapai,
7/7 tes kritis, 6/6 kelas risiko. Mode beli tidak disentuh.
**Siap upload sebagai Math Version 2, 2026-12-05:** keenam mode dicek ulang (buku cocok dengan lookup
table, semua menang kelipatan 0,1×, tak ada bobot nol). Yang berbeda dari Version 1: buku dan lookup
table `base`, `pillow_hunt`, `flop_spin`; file tiga mode beli dan `index.json` identik. Belum di-upload. Lembar desain
sebelumnya (Flop Wild, ways 5×4) disimpan di `MATH-flop-wild-ways-2026-11-30.md`. Kolom "Model"
di tabel target berasal dari model cepat `design_model_lines.py`; angka SDK ada di bagian
"Terukur di SDK".

Alasan desain ulang (pengguna, 2026-12-02): game kurang terasa seru, tidak ada multiplier, papan
terlalu kecil. Riset pasar hari itu (Engine Insights, 60 rilis baru teratas 30 hari):

- Median std dev rilis baru 34, dan 37,7 untuk 20 rilis baru dengan pemain terbanyak. Desain lama 25,05.
- Median max win 42.000×; 33 dari 60 di atas 25.000×.
- Dari 27 game yang papannya diketahui hanya satu yang 5×4. Pola terbanyak bulan itu 5×5 dengan
  15–19 line dan wild bernomor yang dijumlahkan di satu line (Private Jet, Phoenix 2000,
  Ares No Mercy, Lazy Vampire).
- 13 dari 13 rilis baru yang mekaniknya ditemukan punya multiplier bernomor.
- Di desain lama, 94% sesi Flop Time berakhir di Fluffle ×2.

## Ide dalam angka

Papan 5×5, 15 line tetap. Kelinci fuzzy lop tetap satu-satunya wild dan tetap rebah menyamping,
tapi sekarang **setiap kelinci membawa angka multiplier sendiri**, di base maupun di Flop Time.

- **Flop / Big Flop.** Kelinci mendarat di reel 2–5 lalu rebah ke kiri atau kanan: 2 sel (Flop)
  atau 3 sel (Big Flop, sekitar 20%). Semua sel di bawah badannya wild.
- **Angka kelinci.** Kemenangan line yang lewat kelinci dikali angka kelinci itu. Kalau lewat
  beberapa kelinci, angkanya dijumlahkan (tiap kelinci dihitung sekali).
- **Flop Time.** Kelinci yang rebah tetap tidur dengan angkanya sampai sesi selesai.
- **Fluffle.** Setiap kelinci baru yang ikut tidur **menggandakan angka semua kelinci yang sudah
  tidur**, dan menambah 1 free spin.
- **Tidak pernah tidur sendirian** (hanya tingkat Bonus): kalau sampai free spin ke-3 belum ada
  kelinci baru, satu kelinci pasti datang di spin itu.

Menang besar datang dari Flop Time: angka besar yang jarang (×25 sampai ×500) lalu digandakan oleh
kelinci berikutnya. Kelas volatilitas: tinggi, di tengah pasar rilis baru.

## Aturan yang menggerakkan math

- 5 reel × 5 baris, 15 line tetap, kiri ke kanan mulai reel 1, 3+ berurutan. Bayaran dalam
  kelipatan taruhan total.
- Simbol: H1–H4, L1–L4, kelinci (W), bantal (S, paling banyak satu per reel).
- Paytable (draf model, kelipatan 0,1):

  | Simbol | 3 | 4 | 5 |
  | --- | --- | --- | --- |
  | H1 | 1,2 | 4,0 | 12,0 |
  | H2 | 0,8 | 2,5 | 8,0 |
  | H3 | 0,6 | 2,0 | 5,0 |
  | H4 | 0,5 | 1,2 | 4,0 |
  | L1 | 0,3 | 0,6 | 2,0 |
  | L2 | 0,2 | 0,6 | 1,5 |
  | L3–L4 | 0,2 | 0,5 | 1,2 |

- Kelinci tidak pernah rebah ke reel 1, ke atas bantal, atau ke atas kelinci lain. Kalau tidak
  ada ruang ia tetap satu sel.
- Angka kelinci di base: Flop ×2 (72%), ×3 (16%), ×5 (7%), ×10 (3%), ×25, ×50, ×100 (jarang,
  total 2%). Big Flop mulai dari ×3 dan lebih sering besar.
- Angka kelinci baru di Flop Time: ×2 (92%), lalu ×3, ×5, dan jarang ×25, ×50, ×100, ×250, ×500
  (total 1,5% untuk Flop, 4,7% untuk Big Flop). Batas angka setelah digandakan: ×5.000.
- Flop Time 7 free spin. 3 / 4 / 5 bantal memberi tingkat:
  - **Bonus:** 1 kelinci tidur, ditambah aturan tidak pernah sendirian.
  - **Super:** 2 kelinci tidur, angka awal ×5 sampai ×50, jarang ×100, ×250, ×500 (1,3%).
  - **Epic:** 3 kelinci tidur, angka awal ×10 sampai ×50, jarang ×100, ×250, ×500 (1,4%).
- 3+ bantal di Flop Time menambah 5 spin.
- Batas menang 50.000× di semua mode.

## Target

| Angka | Target | Alasan / sumber | Model 2 Des |
| --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine; mayoritas game teratas | 95,75% (disetel di SDK lewat frekuensi bantal) |
| Hit rate base | 20–26% | Game line; ways lama 32,7% | 21,5% |
| Kelinci di base | 1 dari 8–10 spin | Angka multiplier terlihat sering | 1 dari 9,1 |
| Porsi RTP base dari spin berkelinci | dilaporkan | Kelinci adalah mesin base | 0,472 dari 0,567 |
| Flop Time muncul | 1 dari 290–330 | Patokan 1 dari 200–450 | 1 dari 317 |
| Rata-rata menang Flop Time (campuran alami) | 120–135× | Mengikuti harga Bonus | 123,7× |
| RTP base / Flop Time | 55–59% / 38–42% | Patokan 59/38 sampai 75/25 | 56,7% / 39,0% |
| Std dev base | 33–40 | Median rilis baru 34; 20 teratas 37,7 | 38,0 |
| Max win dan peluangnya | 50.000×, lebih sering dari 1 dari 10 juta | Pedoman Engine | 1 dari 16,3 juta (**meleset**, disetel di SDK) |
| Menang ≥ 10.000× | dilaporkan | Ekor tidak boleh berlubang | 1 dari 431 ribu |
| Menang di bawah taruhan (dari semua hit) | ≤ 65%, dilaporkan | Tidak ada batas resmi | 64,9% |
| Beli Bonus: harga / balik modal / median / di bawah 10% harga | ~120× / ≥ 17% / ≥ 0,28× / ≤ 22% | Harga = nilai ÷ RTP | 121× / 17,3% / 0,29× / 21,7% |
| Beli Super: sama | ~300× / ≥ 25% / ≥ 0,4× / ≤ 18% | sama | 292× / 26,2% / 0,42× / 17,4% |
| Beli Epic: sama | ~1.000× / ≥ 30% / ≥ 0,55× / ≤ 10% | sama | 1.069× / 31,2% / 0,57× / 9,4% |

Penghitung model:

- Kelinci tidur di akhir sesi Bonus: 2 kelinci 90,1%, 3 kelinci 9,2%, 4+ 0,6%.
- Angka tertinggi di akhir sesi Bonus: ≥ ×5 di 26,7% sesi, ≥ ×10 di 9,8%, ≥ ×100 di 2,3%,
  ≥ ×500 di 0,3%.
- Hampir seluruh varians ada di Flop Time (E[x²] 1.394 dari 1.444).
- Menang base ≥ 20× 1 dari 215 spin, ≥ 100× 1 dari 1.521, ≥ 1.000× 1 dari 500 ribu.

## Terukur di SDK (2026-12-02)

| Mode | Harga | RTP | Std dev | Hit | Flop Time | 50.000× | Balik modal | Median | Di bawah 10% harga |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 1× | 96,698% | 39,0 | 26,1% | 1 dari 297 (alami 1 dari 314) | 1 dari 7,05 juta | — | — | — |
| pillow_hunt | 3× | 96,698% | 30,4 | 27,2% | 1 dari 53,4 | 1 dari 1,27 juta | — | — | — |
| flop_spin | 3,7× | 96,698% | 10,5 | 59,4% | 1 dari 350 | 1 dari 7,16 juta | — | — | — |
| flop_time (Bonus) | 140× | 96,698% | 6,1 | 100% | — | 1 dari 36,3 ribu | 15,5% | 0,27× | 22,5% |
| snuggle (Super) | 300× | 96,698% | 3,4 | 100% | — | 1 dari 19,9 ribu | 21,2% | 0,33× | 18,9% |
| fluffle (Epic) | 1.000× | 96,698% | 1,9 | 100% | — | 1 dari 6,1 ribu | 27,2% | 0,51× | 10,4% |

- **Ekor mode putar dibentuk lewat bobot** (keputusan pengguna 2026-12-02: 50.000× tetap, std dev
  ke target). Di base, pillow_hunt dan flop_spin, menang dari 5.000× sampai di bawah max win
  dikali (5.000 ÷ menang)^0,801; buku max win tidak diskala (v1: eksponen 0,691, buku max win dikali 0,75). Eksponen diselesaikan supaya std dev
  base 39,0 (`config.tail_shape`, `game_weights.py`). Tanpa pembentukan ini std dev base 50,0.
  Akibatnya rata-rata Flop Time yang terpicu di mode putar 126,5× (alami 146,1×) dan Flop Time
  sedikit lebih sering dari alaminya (1 dari 297 lawan 1 dari 314).
- Puncak distribusi base: rentang 25.000×–50.000× (tanpa max win) 1 dari 5,28 juta, max win 1 dari
  7,05 juta. Audit tidak menandai apa pun; semua pita menang terisi.
- Mode beli tetap alami dengan kemiringan kecil: Bonus 139,0× ÷ 0,967 (θ = −0,008), Super 302,0×
  (θ = −0,017), Epic 999,3× (θ = −0,022). Jadi sesi Bonus yang dibeli sedikit lebih berekor
  daripada Bonus yang terpicu di mode putar.
- Engine: 7 dari 7 tes kritis lolos, 0 dari 6 kelas risiko gagal, taruhan dasar maksimum $500
  (dibatasi harga mode 1.000×). Batas dibaca dari halaman Studio pada 2026-11-12.
- Base: RTP base game 54,2%, Flop Time 42,5%. ETL > 40× 0,547 (batas 0,9).
- Menang di bawah taruhan 68,8% dari semua hit. Kelinci di base 1 dari 8,8 spin; sekitar 83% RTP
  base game datang dari spin berkelinci.
- Sesi Bonus: rata-rata 8,3 spin; aturan tidak pernah sendirian terpakai di 92% sesi; 87,7%
  sesi berakhir dengan 2 kelinci, 11,4% dengan 3, 0,9% dengan 4+. Angka tertinggi di akhir sesi
  di bawah ×5 di 71,6% sesi; ≥ ×100 di 2,3% sesi, dan sesi itu membawa 46% RTP mode.
- Semua target di `math_targets.json` tercapai. Jumlah buku 50.000× per mode kecil; peluangnya
  berdiri di atas sampel ekor.
- Sempat dicoba dan dibatalkan hari yang sama: batas 42.000× dengan angka ekstrem ditipiskan.

## Harga yang dibayar untuk volatilitas ini

Dibanding desain lama, sesi beli jadi lebih sering kosong:

| | Desain lama (flop_time 139×) | Desain ini (Bonus ~121×) |
| --- | --- | --- |
| Balik modal | 19,3% | 17,3% |
| Median ÷ harga | 0,59× | 0,29× |
| Di bawah 10% harga | 3,5% | 21,7% |
| Std dev base | 25,05 | 38,0 |

Model varian dengan banyak kelinci kecil dan tanpa angka besar memberi sesi yang jarang kosong
(13,6%, median 0,50×) tapi std dev hanya 14,6. Dua sifat ini berlawanan; lembar ini memilih
ekor yang gemuk.

## Mode

| Mode (id) | Harga | Yang berubah bagi pemain |
| --- | --- | --- |
| base | 1× | Permainan normal |
| pillow_hunt | 3× | Flop Time sekitar 5,5× lebih sering (1 dari 53,4 lawan 1 dari 296,7 di base) |
| flop_spin | 3,7× | Satu spin dengan kelinci pasti |
| flop_time (Bonus) | 140× | Flop Time, 1 kelinci dan tidak akan sendirian |
| snuggle (Super) | 300× | Flop Time, 2 kelinci dengan angka awal ×5–×500 |
| fluffle (Epic) | 1.000× | Flop Time, 3 kelinci dengan angka awal ×10–×500 |

Enam mode, id sama dengan desain lama supaya frontend tidak ganti nama.

## Keputusan dan pertanyaan terbuka

- Pengguna, 2026-12-02: setuju 5×5, 15 line, kelinci bernomor di base, Fluffle menggandakan
  angka, tiga tingkat Flop Time, max win 50.000×, std dev 33–40.
- Pengguna, 2026-12-02: setuju sesi Bonus kosong sekitar 22% demi volatilitas; setuju max win
  harus terjangkau dari semua mode dengan peluang naik per anak tangga beli.
- Pengguna, 2026-12-02: Epic tetap 1.000×; tidak menambah twist sebelum game dimainkan
  (kandidat kalau perlu: kelinci yang digandakan meregang jadi 3 sel).
- Pengguna, 2026-12-05: busur Bonus dibiarkan sampai game dimainkan di ponsel. Model cepat hari itu:
  kelinci alami 2× lebih sering hanya menurunkan sesi dua-kelinci dari 90% ke 81% dan menaikkan nilai
  Super/Epic sekitar 25%; kelinci ketiga yang dijamin (spin 6) membuat setiap sesi ×2 → ×4 → ×8 tapi
  menaikkan nilai Bonus dari 130× ke 260–320×, di atas Super, jadi itu desain ulang tangga harga.
- Pilihan lead yang belum disetujui: +1 free spin per kelinci baru; Flop Time 7 spin; harga Bonus
  140×.
- Frontend (papan 5×5, 15 line, angka di kelinci, aturan dan paytable) sudah mengikuti math ini.
