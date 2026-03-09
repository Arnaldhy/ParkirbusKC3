import numpy as np

# Karena deteksi dilakukan oleh YOLO, kita tidak memerlukan cv2 di sini
# Namun, beberapa fungsi cv2 mungkin diperlukan jika Anda menggunakan 
# tipe data spesifik, tapi untuk logic dasar ini, kita hanya butuh numpy.

class HumanTracker:
    """
    Mengimplementasikan pelacakan objek berdasarkan kedekatan Euclidean.
    Mendukung 'lost tracking' menggunakan mekanisme max_age.
    """
    # ➡️ FIX: Tambahkan max_age sebagai parameter default
    def __init__(self, max_distance=70, max_age=15): 
        # tracked_objects kini menyimpan dictionary: {id: {'rect': [x1, y1, x2, y2], 'age': 0}}
        self.tracked_objects = {}  
        self.max_distance = max_distance
        self.next_object_id = 1
        self.max_age = max_age  # Jumlah frame objek dapat hilang sebelum dihapus

    def update(self, new_rectangles):
        """
        Memperbarui pelacak dengan deteksi baru dari YOLO, 
        menerapkan mekanisme 'max_age' untuk objek yang hilang.
        """
        updated_objects_data = {}
        matched_new_rects_indices = set()
        matched_old_ids = set()
        
        # 1. Mencoba mencocokkan deteksi baru dengan objek yang sudah dilacak (Greedy matching)
        for i, new_rect in enumerate(new_rectangles):
            best_match_id = -1
            min_distance = self.max_distance + 1
            # Hitung pusat persegi panjang baru
            new_center = ((new_rect[0] + new_rect[2]) / 2, (new_rect[1] + new_rect[3]) / 2)

            for obj_id, obj_data in self.tracked_objects.items():
                if obj_id in matched_old_ids:
                    continue 
                
                obj_rect = obj_data['rect']
                # Hitung pusat persegi panjang lama
                obj_center = ((obj_rect[0] + obj_rect[2]) / 2, (obj_rect[1] + obj_rect[3]) / 2)
                
                # Jarak Euclidean
                distance = ((new_center[0] - obj_center[0]) ** 2 + 
                            (new_center[1] - obj_center[1]) ** 2) ** 0.5

                if distance <= self.max_distance and distance < min_distance:
                    min_distance = distance
                    best_match_id = obj_id
            
            # Jika ditemukan kecocokan (MATCHED)
            if best_match_id != -1:
                updated_objects_data[best_match_id] = {
                    'rect': new_rect,
                    'age': 0  # Reset usia
                }
                matched_old_ids.add(best_match_id)
                matched_new_rects_indices.add(i)
        
        # 2. Tangani Objek yang Sebelumnya Dilacak (Update age atau Hapus)
        for obj_id, obj_data in self.tracked_objects.items():
            if obj_id not in matched_old_ids:
                # Objek yang dilacak TAPI TIDAK COCOK dengan deteksi baru (LOST)
                
                if obj_data['age'] < self.max_age:
                    # Pertahankan koordinat lama dan tingkatkan usia
                    updated_objects_data[obj_id] = {
                        'rect': obj_data['rect'],
                        'age': obj_data['age'] + 1 
                    }
        
        # 3. Tangani Deteksi Baru yang Tidak Cocok (NEW)
        for i, new_rect in enumerate(new_rectangles):
            if i not in matched_new_rects_indices:
                updated_objects_data[self.next_object_id] = {
                    'rect': new_rect,
                    'age': 0
                }
                self.next_object_id += 1

        # Perbarui dictionary pelacakan utama
        self.tracked_objects = updated_objects_data

        # Kembalikan hanya ID dan Rects untuk ditampilkan
        return {obj_id: data['rect'] for obj_id, data in self.tracked_objects.items()}

# ➡️ PERLU: Mengganti nama kelas menjadi 'Tracker' agar sesuai dengan impor di skrip utama
Tracker = HumanTracker 

# ---------------------------------------------------------------------
# ⭐️ TAMBAHAN UTAMA: FUNGSI GENERATE NOTIFIKASI AC SESUAI TUGAS 2 ⭐️
# ---------------------------------------------------------------------

def generate_ac_notification(human_count):
    """
    Menghasilkan notifikasi AC berdasarkan jumlah orang yang dilacak.
    
    Persyaratan Tugas 2:
    1. > 1 orang: "AC Menyala"
    2. > 2 orang: "Suhu AC Diturunkan"
    3. = 0 orang: "AC Dimatikan"
    """
    if human_count == 0:
        return "AC Dimatikan"
    elif human_count > 2: # Termasuk 3, 4, dst. Prioritas lebih tinggi dari (> 1)
        return "Suhu AC Diturunkan"
    elif human_count > 1: # Artinya, hanya 2 orang yang akan masuk ke sini, karena > 2 sudah ditangani.
        return "AC Menyala"
    else: # Jika human_count == 1
        # Berdasarkan persyaratan, tidak ada notifikasi spesifik untuk 1 orang, 
        # maka kita bisa mengasumsikan AC tetap mati atau status tidak berubah.
        return "Status AC: Tidak Ada Perubahan (1 Orang Terdeteksi)"

# ---------------------------------------------------------------------
# ⬇️ BLOK PENGUJIAN LOGIKA TRACKER DAN NOTIFIKASI ⬇️
# ---------------------------------------------------------------------

if __name__ == '__main__':
    # Contoh Penggunaan dan Pengujian Logika Tracker
    print("--- Memulai Pengujian Tracker dan Logika AC ---")
    
    # Inisialisasi Tracker
    tracker = Tracker(max_distance=50, max_age=5)
    
    # --- Frame 1: Dua objek terdeteksi (Count = 2) ---
    detections_frame1 = [
        [100, 100, 150, 150], # Objek 1
        [300, 300, 350, 350]  # Objek 2
    ]
    tracked_f1 = tracker.update(detections_frame1)
    count_f1 = len(tracked_f1)
    notif_f1 = generate_ac_notification(count_f1) # Harusnya "AC Menyala"
    print(f"\n[Frame 1] Jumlah Orang: {count_f1}. Notifikasi: **{notif_f1}**")
    print(f"[Frame 1] Hasil Tracked: {tracked_f1}")
    
    # --- Frame 2: Tiga objek terdeteksi (Count = 3) ---
    detections_frame2 = [
        [105, 105, 155, 155], # Cocok dengan ID 1
        [500, 500, 550, 550],  # Objek 3 (ID baru)
        [600, 600, 650, 650]   # Objek 4 (ID baru)
    ]
    # NOTE: ID 2 akan hilang (age=1), tapi total tracked tetap 3 (1+3+4)
    tracked_f2 = tracker.update(detections_frame2)
    count_f2 = len(tracked_f2)
    notif_f2 = generate_ac_notification(count_f2) # Harusnya "Suhu AC Diturunkan"
    print(f"\n[Frame 2] Jumlah Orang: {count_f2}. Notifikasi: **{notif_f2}**")
    print(f"[Frame 2] Hasil Tracked: {tracked_f2}")

    # --- Frame 3: Hanya satu objek terdeteksi (Count = 1) ---
    detections_frame3 = [
        [110, 110, 160, 160] # Cocok dengan ID 1
    ]
    # NOTE: ID 3 dan ID 4 akan hilang (age=1). ID 2 akan hilang (age=2).
    tracked_f3 = tracker.update(detections_frame3)
    count_f3 = len(tracked_f3)
    notif_f3 = generate_ac_notification(count_f3) # Harusnya "Status AC: Tidak Ada Perubahan (1 Orang Terdeteksi)"
    print(f"\n[Frame 3] Jumlah Orang: {count_f3}. Notifikasi: **{notif_f3}**")
    print(f"[Frame 3] Hasil Tracked: {tracked_f3}")
    
    # --- Frame 4: Tidak ada objek terdeteksi (Count = 0) ---
    detections_frame4 = []
    # NOTE: ID 1 akan hilang (age=1).
    tracked_f4 = tracker.update(detections_frame4)
    count_f4 = len(tracked_f4)
    notif_f4 = generate_ac_notification(count_f4) # Harusnya "AC Dimatikan"
    print(f"\n[Frame 4] Jumlah Orang: {count_f4}. Notifikasi: **{notif_f4}**")
    print(f"[Frame 4] Hasil Tracked: {tracked_f4}")
    
    # Simulasikan frame yang dilewati hingga objek terakhir terhapus (max_age = 5)
    for i in range(5):
        # Update dengan deteksi kosong (ID 1 terus hilang)
        tracked_fn = tracker.update([])
        
    print(f"\n[Frame N] Setelah objek terakhir hilang total, Jumlah Orang: {len(tracker.tracked_objects)}")
    # Hasil: Semua objek seharusnya tidak ada lagi.
    print(f"Tracker Internal: {tracker.tracked_objects}")