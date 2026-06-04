# Penjelasan Alur
1. Terdapat gambar baju yang sudah ada aruco markernya dengan ukuran 10x10 cm
2. Dari gambar baju tersebut, kita perlu membuat code untuk mencari keypoint/landmark nya. Keypoint/landmark itu seperti titik-titik yang digunakan untuk mengukur dari satu titik ke titik lain. Untuk mencari titik/keypoint/landmark itu sendiri ada 2 cara yang sudah diimplementasi:
- 2.1. Cara pertama menggunakan model untuk deteksi keypoint, namun modelnya terbatas untuk 13 jenis pakaian saja (short_sleeved_shirt, long_sleeved_shirt, dan lain-lain).
- 2.2. Cara kedua yaitu langsung saja keypoint nya ditentukan secara manual oleh manusia. Sudah dibuat sistem berbasis website untuk memilih keypoint nya secara manual.
3. Setelah dapet titik-titiknya, kita perlu mendeteksi aruco marker nya terlebih dahulu, lalu akan didapat berapa ukuran aruco marker tersebut dalam pixel. Misalkan mode mendeteksi bahwa ukuran aruco marker di gambar adalah 300x300 pixel. Karena kita tahu ukuran aslinya adalah 10x10 cm, maka kira-kira 1 cm itu sekitar 30 pixel. Inilah acuan yang bisa digunakan untuk mengukur jarak antar keypoint
4. Terakhir tinggal cari keypoint A dengan keypoint B yang mau dicari jaraknya. Misalkan jarak A dan B pada gambar adalah 1500 pixel, berarti jarak aslinya adalah 50cm.

# Penjelasan Cara Run Code
## Penjelasan File dan Folder
- image_input: tempat menaruh gambar baju yang sudah ada aruco marker
- image_output: hasil gambar baju yang sudah ada ukurannya
- web: untuk sistem berbasis website seperti yang dijelaskan pada 2.2
- ukur_garmen.py: code utama untuk mengukur menggunakan cara 2.1
- res50_deepfashion2_short_sleeved_shirt_256x192-21e1c5da_20221208.pth: model untuk mendeteksi keypoint pada jenis pakaian short sleeved shirt (sesuai cara 2.1)
- requirements.txt: library-library yang perlu diinstall terlebih dahulu. disarankan menggunakan virtual environment di anaconda prompt untuk menghindari terjadinya error

## Penjelasan Cara 2.1.
- 1. Siapkan gambar baju yang sudah ada aruco markernya (contohnya bisa pakai kaos_biru_with_aruco_flipped.jpg)

- 2. Modifikasi path-path file yang terdapat pada kode `ukur_garmen.py` sesuai dengan path milik kalian

- 3. Di anaconda prompt (pastikan sudah install library di requirements.txt), sesuaikan path, lalu jalankan command `python ukur_garmen.py`

## Penjelasan Cara 2.2.
- 1. Buka 2 command prompt (cmd), 1 untuk jalanin backend, 1 untuk jalanin frontend
- 2. Di cmd backend, jalankan command `python server.py`
- 3. Di cmd frontend, jalankan command `npm start`, setelah itu harusnya akan muncul localhost
- 4. Upload gambar pakaian yang sudah ada aruco markernya (contohnya bisa pakai kaos_biru_with_aruco_flipped.jpg)
- 5. Pilih 2 keypoint sebagai jarak yang ingin dicari, beri nama, ulangi 



