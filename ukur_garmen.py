import cv2
import cv2.aruco as aruco
import numpy as np
import math
import logging
from mmpose.apis import MMPoseInferencer

# ===================================================================
# KONFIGURASI (Ubah bagian ini sesuai kebutuhan Anda)
# ===================================================================

# --- Konfigurasi Marker ArUco ---
MARKER_REAL_LENGTH_CM = 10.0

# --- Konfigurasi Gambar ---
# UBAH INI SESUAI NAMA FILE
BASE = 'kaos_rainbow_with_aruco'

IMAGE_PATH = 'image_input/' + BASE + '.jpg'
OUTPUT_IMAGE_PATH = 'image_output/' + 'output_'+BASE+'.jpg'

# --- Konfigurasi Pengukuran ---
GARMENT_MEASUREMENTS = {
    "Lebar Dada (Ketiak-Ketiak)": (12, 18),
    "Panjang Tangan": (8, 9),
    "Panjang Lengan": (6, 8),
    "Tinggi": (0, 15),
    "Lebar Pinggang": (14, 16),
}

# --- [MODIFIKASI BARU] ---
# Atur posisi kustom untuk setiap label teks di sini.
# Nilai adalah (x_offset, y_offset) dari titik tengah garis.
# Anda bisa mengubah nilai ini untuk menyempurnakan posisi label.
CUSTOM_TEXT_OFFSETS = {
    # Format: "Nama Pengukuran": (x_offset, y_offset)
    "Panjang Lengan": (-150, -30),      # Pindah ke kiri atas dari garis lengan
    "Panjang Tangan": (-100, 50),         # Pindah jauh ke kiri dari garis tangan
    "Lebar Dada (Ketiak-Ketiak)": (30, -20), # Pindah ke atas dari garis dada
    "Lebar Pinggang": (20, 35),           # Pindah ke bawah dari garis pinggang
    "Tinggi": (20, -200),                   # Pindah ke kanan dari garis tinggi vertikal
}
# Posisi default jika tidak ada pengaturan kustom
DEFAULT_TEXT_OFFSET = (20, -20)
# --- [AKHIR MODIFIKASI BARU] ---


KEYPOINT_SCORE_THRESHOLD = 0.3

# ===================================================================
# FUNGSI BANTU
# ===================================================================

def get_pixel_distance(p1, p2):
    """Menghitung jarak Euclidean antara dua titik dalam piksel."""
    return math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)

# ===================================================================
# PROSES UTAMA
# ===================================================================

def main():
    # 1. Inisialisasi
    logging.basicConfig(level=logging.INFO)
    aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
    aruco_params = aruco.DetectorParameters()
    aruco_detector = aruco.ArucoDetector(aruco_dict, aruco_params)

    config_file = r'C:\Users\alifb\Documents\VSCODE\PREP\mmpose\configs\fashion_2d_keypoint\topdown_heatmap\deepfashion2\td-hm_res50_6xb64-210e_deepfasion2-short-sleeved-shirt-256x192.py'
    checkpoint_file = r'C:\Users\alifb\Documents\VSCODE\PREP\res50_deepfashion2_short_sleeved_shirt_256x192-21e1c5da_20221208.pth'

    print("Menginisialisasi model FASHION...")
    inferencer = MMPoseInferencer(
        pose2d=config_file,
        pose2d_weights=checkpoint_file,
        device='cuda:0'
    )
    print("Model siap.")

    # 2. Muat Gambar
    image = cv2.imread(IMAGE_PATH)
    if image is None:
        print(f"FATAL: Gagal memuat gambar dari path: {IMAGE_PATH}")
        return
    
    output_image = image.copy()

    # 3. Deteksi ArUco dan Kalibrasi Skala
    print(f"\nMencari marker ArUco di '{IMAGE_PATH}'...")
    corners, ids, _ = aruco_detector.detectMarkers(image)

    if ids is None or len(ids) == 0:
        print("FATAL: Tidak ada marker ArUco yang terdeteksi.")
        return

    print(f"Marker ArUco dengan ID {ids[0][0]} terdeteksi.")
    aruco.drawDetectedMarkers(output_image, corners, ids)
    
    marker_corners = corners[0][0]
    side1 = get_pixel_distance(marker_corners[0], marker_corners[1])
    side2 = get_pixel_distance(marker_corners[1], marker_corners[2])
    avg_pixel_dist = (side1 + side2) / 2
    pixels_per_cm = avg_pixel_dist / MARKER_REAL_LENGTH_CM
    print(f"Skala berhasil dikalibrasi: {pixels_per_cm:.2f} piksel/cm")

    # 4. Deteksi Landmark Garmen
    print("\nMendeteksi landmark garmen...")
    result_generator = inferencer(image, show=False)
    results = [res for res in result_generator]
    print("Deteksi landmark selesai.")

    if not (results and results[0]['predictions'] and results[0]['predictions'][0]):
        print("FATAL: Model tidak berhasil mendeteksi landmark garmen pada gambar.")
        return

    # 5. Hitung Pengukuran dan Visualisasi
    keypoints = np.array(results[0]['predictions'][0][0]['keypoints'])
    keypoint_scores = np.array(results[0]['predictions'][0][0]['keypoint_scores'])
    
    print("\n--- HASIL PENGUKURAN GARMEN ---")
    
    for name, (idx1, idx2) in GARMENT_MEASUREMENTS.items():
        if idx1 >= len(keypoint_scores) or idx2 >= len(keypoint_scores):
            print(f"Pengukuran '{name}' dilewati karena indeks keypoint ({idx1}, {idx2}) di luar rentang.")
            continue
            
        if keypoint_scores[idx1] > KEYPOINT_SCORE_THRESHOLD and keypoint_scores[idx2] > KEYPOINT_SCORE_THRESHOLD:
            point1 = keypoints[idx1]
            point2 = keypoints[idx2]
            
            pixel_dist = get_pixel_distance(point1, point2)
            cm_dist = pixel_dist / pixels_per_cm
            
            print(f"{name.ljust(35)}: {cm_dist:.2f} cm")

            p1_int = tuple(point1.astype(int))
            p2_int = tuple(point2.astype(int))
            
            # Gambar garis pengukuran menjadi lebih tebal dan berwarna cerah (Magenta)
            cv2.line(output_image, p1_int, p2_int, (255, 0, 255), 4)

            # --- [MODIFIKASI PENEMPATAN TEKS] ---
            text = f"{cm_dist:.2f} cm"
            midpoint_x = int((p1_int[0] + p2_int[0]) / 2)
            midpoint_y = int((p1_int[1] + p2_int[1]) / 2)
            
            # Dapatkan offset kustom untuk pengukuran ini, atau gunakan offset default
            offset = CUSTOM_TEXT_OFFSETS.get(name, DEFAULT_TEXT_OFFSET)
            text_position = (midpoint_x + offset[0], midpoint_y + offset[1])
            
            # Gambar outline hitam yang tebal
            cv2.putText(output_image, text, text_position, 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        1.0, (0, 0, 0), 5)
                        
            # Gambar teks utama (putih) di atas outline
            cv2.putText(output_image, text, text_position, 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        1.0, (255, 255, 255), 2)
            # --- [AKHIR MODIFIKASI PENEMPATAN TEKS] ---

        else:
            print(f"Pengukuran '{name}' dilewati karena skor keypoint terlalu rendah.")

    # Gambar semua keypoint menjadi lebih besar dan jelas dengan outline
    for i, score in enumerate(keypoint_scores):
        if score > KEYPOINT_SCORE_THRESHOLD:
            point = keypoints[i].astype(int)
            cv2.circle(output_image, tuple(point), 10, (0, 0, 0), -1)
            cv2.circle(output_image, tuple(point), 7, (0, 255, 255), -1)

    # 6. Simpan Hasil Akhir
    cv2.imwrite(OUTPUT_IMAGE_PATH, output_image)
    print(f"\nSUKSES! Gambar hasil pengukuran disimpan di '{OUTPUT_IMAGE_PATH}'")

if __name__ == '__main__':
    main()