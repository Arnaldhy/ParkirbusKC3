import numpy as np
import cv2
import time

# PASTIKAN ANDA SUDAH MENJALANKAN: pip install opencv-python numpy

# ---------------------------------------------------------------------
# KELAS TRACKER (SAMA SEPERTI SEBELUMNYA)
# ---------------------------------------------------------------------

class HumanTracker:
    """Mengimplementasikan pelacakan objek berdasarkan kedekatan Euclidean."""
    def __init__(self, max_distance=70, max_age=15): 
        self.tracked_objects = {}  
        self.max_distance = max_distance
        self.next_object_id = 1
        self.max_age = max_age  

    def update(self, new_rectangles):
        updated_objects_data = {}
        matched_new_rects_indices = set()
        matched_old_ids = set()
        
        for i, new_rect in enumerate(new_rectangles):
            best_match_id = -1
            min_distance = self.max_distance + 1
            new_center = ((new_rect[0] + new_rect[2]) / 2, (new_rect[1] + new_rect[3]) / 2)

            for obj_id, obj_data in self.tracked_objects.items():
                if obj_id in matched_old_ids:
                    continue 
                
                obj_rect = obj_data['rect']
                obj_center = ((obj_rect[0] + obj_rect[2]) / 2, (obj_rect[1] + obj_rect[3]) / 2)
                
                # Jarak Euclidean
                distance = np.sqrt((new_center[0] - obj_center[0]) ** 2 + 
                                   (new_center[1] - obj_center[1]) ** 2)

                if distance <= self.max_distance and distance < min_distance:
                    min_distance = distance
                    best_match_id = obj_id
            
            if best_match_id != -1:
                updated_objects_data[best_match_id] = {'rect': new_rect, 'age': 0}
                matched_old_ids.add(best_match_id)
                matched_new_rects_indices.add(i)
        
        for obj_id, obj_data in self.tracked_objects.items():
            if obj_id not in matched_old_ids:
                if obj_data['age'] < self.max_age:
                    updated_objects_data[obj_id] = {'rect': obj_data['rect'], 'age': obj_data['age'] + 1 }
        
        for i, new_rect in enumerate(new_rectangles):
            if i not in matched_new_rects_indices:
                updated_objects_data[self.next_object_id] = {'rect': new_rect, 'age': 0}
                self.next_object_id += 1

        self.tracked_objects = updated_objects_data
        return {obj_id: data['rect'] for obj_id, data in self.tracked_objects.items()}

Tracker = HumanTracker 

# ---------------------------------------------------------------------
# FUNGSI LOGIKA AC (SAMA SEPERTI SEBELUMNYA)
# ---------------------------------------------------------------------

def generate_ac_notification(human_count):
    """Menghasilkan notifikasi AC berdasarkan jumlah orang yang dilacak (Tugas 2)."""
    if human_count == 0:
        return "AC Dimatikan"
    elif human_count > 2:
        return "Suhu AC Diturunkan"
    elif human_count > 1:
        return "AC Menyala"
    else:
        return "Status AC: Tidak Ada Perubahan (1 Orang Terdeteksi)"

# ---------------------------------------------------------------------
# ⭐️ FUNGSI DETEKSI DUMMY (TEMPORER) ⭐️
# Ganti fungsi ini dengan pemanggilan model YOLO Anda yang sebenarnya.
# ---------------------------------------------------------------------
def detect_humans_dummy(frame):
    """
    Fungsi placeholder ini harus diganti dengan pemanggilan model deteksi 
    objek Anda yang sebenarnya (misalnya, model YOLO atau Haarcascade).
    
    Saat ini, hanya mengembalikan deteksi kosong.
    """
    # GANTI BARIS INI dengan: return yolo_model.predict(frame)
    return []

# ---------------------------------------------------------------------
# ⭐️ LOOP UTAMA REAL-TIME DENGAN KAMERA ⭐️
# ------------------------------------------------