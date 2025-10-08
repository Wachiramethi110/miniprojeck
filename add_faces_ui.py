"""
โปรแกรมเพิ่มรูปภาพใบหน้า - รองรับถ่ายหลายคน คนละ 10 รูป
"""
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import os

class AddFacesUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📸 เพิ่มรูปภาพใบหน้า - Face Recognition")
        self.root.geometry("1400x800")
        self.root.configure(bg="#ecf0f1")
        
        self.known_faces_dir = "known_faces"
        self.camera = None
        self.is_camera_on = False
        self.captured_photos = []
        self.current_frame = None
        
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
        
        self.setup_ui()
        self.load_existing_faces()
    
    def setup_ui(self):
        # Header
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=70)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="📸 เพิ่มรูปภาพใบหน้า | ถ่ายได้คนละ 10 รูป", 
                font=("Arial", 18, "bold"), bg="#2c3e50", fg="white").pack(pady=20)
        
        # Main Container
        main_frame = tk.Frame(self.root, bg="#ecf0f1")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Left Panel - กล้อง
        left_frame = tk.LabelFrame(main_frame, text="📷 กล้อง", font=("Arial", 12, "bold"),
                                   bg="#ecf0f1", fg="#2c3e50", padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # จอแสดงผลกล้อง (ขยายขนาด)
        self.image_label = tk.Label(left_frame, text="📷 กดเปิดกล้องเพื่อเริ่มถ่ายรูป",
                                    bg="#34495e", fg="white", font=("Arial", 12), bd=3)
        self.image_label.pack(pady=5, fill=tk.BOTH, expand=True)
        
        # ปุ่มควบคุม
        btn_frame = tk.Frame(left_frame, bg="#ecf0f1")
        btn_frame.pack(pady=5)
        
        self.camera_btn = tk.Button(btn_frame, text="📷 เปิดกล้อง", command=self.toggle_camera,
                                    bg="#9b59b6", fg="white", font=("Arial", 10, "bold"),
                                    padx=15, pady=8, cursor="hand2")
        self.camera_btn.pack(side=tk.LEFT, padx=3)
        
        self.capture_btn = tk.Button(btn_frame, text="📸 ถ่ายรูป", command=self.capture_photo,
                                     bg="#e67e22", fg="white", font=("Arial", 10, "bold"),
                                     padx=15, pady=8, state=tk.DISABLED, cursor="hand2")
        self.capture_btn.pack(side=tk.LEFT, padx=3)
        
        # จำนวนรูป
        self.photo_count_label = tk.Label(left_frame, text="📊 รูปที่ถ่าย: 0/10",
                                          font=("Arial", 11, "bold"), bg="#ecf0f1", fg="#e74c3c")
        self.photo_count_label.pack(pady=5)
        
        # ชื่อ
        tk.Label(left_frame, text="👤 ชื่อ/รหัส:", font=("Arial", 10, "bold"),
                bg="#ecf0f1").pack(anchor=tk.W, padx=5)
        self.name_entry = tk.Entry(left_frame, font=("Arial", 11), width=30)
        self.name_entry.pack(pady=3, padx=5, fill=tk.X)
        self.name_entry.insert(0, "กรอกชื่อ...")
        self.name_entry.config(fg="gray")
        self.name_entry.bind("<FocusIn>", self.on_entry_focus_in)
        self.name_entry.bind("<FocusOut>", self.on_entry_focus_out)
        
        # ปุ่มบันทึก/ล้าง
        btn_frame2 = tk.Frame(left_frame, bg="#ecf0f1")
        btn_frame2.pack(pady=5)
        
        tk.Button(btn_frame2, text="💾 บันทึก", command=self.save_all_photos,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=3)
        
        tk.Button(btn_frame2, text="🗑️ ล้าง", command=self.clear_captured_photos,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=3)
        
        # Right Panel - รายการ
        right_frame = tk.LabelFrame(main_frame, text="📋 รายการรูปในระบบ",
                                    font=("Arial", 12, "bold"), bg="#ecf0f1", fg="#2c3e50", padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(right_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.faces_listbox = tk.Listbox(right_frame, font=("Arial", 10), yscrollcommand=scrollbar.set,
                                        bg="white", selectbackground="#3498db")
        self.faces_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.faces_listbox.yview)
        
        btn_right = tk.Frame(right_frame, bg="#ecf0f1")
        btn_right.pack(pady=5)
        
        tk.Button(btn_right, text="🗑️ ลบ", command=self.delete_selected,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=3)
        
        tk.Button(btn_right, text="🔄 รีเฟรช", command=self.load_existing_faces,
                 bg="#95a5a6", fg="white", font=("Arial", 10, "bold"),
                 padx=15, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=3)
        
        # Status Bar
        self.status_label = tk.Label(self.root, text="✅ พร้อมใช้งาน", bg="#34495e", fg="white",
                                     font=("Arial", 9), anchor=tk.W, padx=10)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_entry_focus_in(self, e):
        if self.name_entry.get() == "กรอกชื่อ...":
            self.name_entry.delete(0, tk.END)
            self.name_entry.config(fg="black")
    
    def on_entry_focus_out(self, e):
        if not self.name_entry.get():
            self.name_entry.insert(0, "กรอกชื่อ...")
            self.name_entry.config(fg="gray")
    
    def toggle_camera(self):
        if not self.is_camera_on:
            self.start_camera()
        else:
            self.stop_camera()
    
    def start_camera(self):
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            messagebox.showerror("Error", "ไม่สามารถเปิดกล้องได้")
            return
        self.is_camera_on = True
        self.camera_btn.config(text="⏹️ ปิด", bg="#e74c3c")
        self.capture_btn.config(state=tk.NORMAL)
        self.status_label.config(text="กล้องเปิดอยู่")
        self.update_camera()
    
    def stop_camera(self):
        self.is_camera_on = False
        if self.camera:
            self.camera.release()
            self.camera = None
        self.camera_btn.config(text="📷 เปิด", bg="#9b59b6")
        self.capture_btn.config(state=tk.DISABLED)
        self.image_label.config(image="", text="กล้องปิด")
        self.status_label.config(text="พร้อมใช้งาน")
    
    def update_camera(self):
        if self.is_camera_on and self.camera:
            ret, frame = self.camera.read()
            if ret:
                self.current_frame = frame.copy()
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_rgb = cv2.resize(frame_rgb, (800, 600))  # ขยายขนาดจอ
                img = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image=img)
                self.image_label.config(image=photo, text="")
                self.image_label.image = photo
            self.root.after(10, self.update_camera)
    
    # ==================== Photo Capture Functions ====================
    def capture_photo(self):
        """
        ถ่ายรูปและเก็บไว้ใน captured_photos
        - จำกัดสูงสุด 10 รูปต่อคน
        - อัพเดทจำนวนรูปที่ถ่าย
        - แสดงข้อความแจ้งเตือน
        """
        if len(self.captured_photos) >= 10:
            messagebox.showwarning("เต็มแล้ว", "ถ่ายรูปได้สูงสุด 10 รูป\nกรุณาบันทึกหรือล้างรูปก่อน")
            return
        
        if self.current_frame is not None:
            # เก็บรูปที่ถ่าย
            self.captured_photos.append(self.current_frame.copy())
            
            # อัพเดทจำนวน
            count = len(self.captured_photos)
            self.photo_count_label.config(text=f"รูปที่ถ่าย: {count}/10")
            
            if count >= 10:
                self.photo_count_label.config(fg="#27ae60")
            
            self.status_label.config(text=f"ถ่ายรูปแล้ว {count} รูป")
            
            # แสดงข้อความแจ้งเตือน
            messagebox.showinfo("สำเร็จ", f"ถ่ายรูปที่ {count}/10 แล้ว")
    
    def clear_captured_photos(self):
        """
        ล้างรูปที่ถ่ายทั้งหมด
        - ยืนยันก่อนลบ
        - ล้าง captured_photos list
        - รีเซ็ตตัวนับ
        """
        if not self.captured_photos:
            messagebox.showinfo("แจ้งเตือน", "ไม่มีรูปที่จะล้าง")
            return
        
        response = messagebox.askyesno(
            "ยืนยัน",
            f"ต้องการล้างรูปที่ถ่ายทั้งหมด ({len(self.captured_photos)} รูป) หรือไม่?"
        )
        
        if response:
            self.captured_photos.clear()
            self.photo_count_label.config(text="รูปที่ถ่าย: 0/10", fg="#e74c3c")
            self.status_label.config(text="ล้างรูปที่ถ่ายแล้ว")
            messagebox.showinfo("สำเร็จ", "ล้างรูปที่ถ่ายทั้งหมดแล้ว")
    
    def save_all_photos(self):
        """
        บันทึกรูปที่ถ่ายทั้งหมดลงโฟลเดอร์ known_faces
        - ตรวจสอบว่ามีรูปและกรอกชื่อแล้ว
        - บันทึกเป็น {ชื่อ}_1.jpg, {ชื่อ}_2.jpg, ...
        - ล้างข้อมูลหลังบันทึกสำเร็จ
        - รองรับการถ่ายหลายคน (แค่เปลี่ยนชื่อ)
        """
        if not self.captured_photos:
            messagebox.showwarning("คำเตือน", "ไม่มีรูปที่จะบันทึก\nกรุณาถ่ายรูปก่อน")
            return
        
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("คำเตือน", "กรุณากรอกชื่อหรือรหัสนักศึกษา")
            return
        
        try:
            saved_count = 0
            for idx, photo in enumerate(self.captured_photos, 1):
                # สร้างชื่อไฟล์
                filename = f"{name}_{idx}.jpg"
                filepath = os.path.join(self.known_faces_dir, filename)
                
                # บันทึกรูป
                cv2.imwrite(filepath, photo)
                saved_count += 1
            
            messagebox.showinfo(
                "สำเร็จ",
                f"บันทึกรูปภาพ {saved_count} รูปเรียบร้อย\nชื่อ: {name}"
            )
            
            # ล้างข้อมูลเพื่อเตรียมถ่ายคนต่อไป
            self.captured_photos.clear()
            self.photo_count_label.config(text="📊 รูปที่ถ่าย: 0/10", fg="#e74c3c")
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, "กรอกชื่อหรือรหัสนักศึกษา...")
            self.name_entry.config(fg="gray")
            self.load_existing_faces()
            self.status_label.config(text=f"✅ บันทึก {saved_count} รูปสำเร็จ | พร้อมถ่ายคนต่อไป")
            
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถบันทึกได้: {str(e)}")
    
    # ==================== File Selection Functions ====================
    def select_image(self):
        """
        เลือกรูปภาพจากไฟล์
        - เปิด file dialog
        - แสดงรูปที่เลือก
        - ปิดกล้องอัตโนมัติ
        """
        # ปิดกล้องก่อน
        if self.is_camera_on:
            self.stop_camera()
        
        file_path = filedialog.askopenfilename(
            title="เลือกรูปภาพ",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_image_path = file_path
            self.display_image(file_path)
            self.status_label.config(text=f"เลือกรูป: {os.path.basename(file_path)}")
    
    def display_image(self, image_path):
        """
        แสดงรูปภาพที่เลือก
        - อ่านรูปด้วย PIL
        - ปรับขนาดให้พอดี
        - แสดงใน image_label
        """
        try:
            # อ่านรูปด้วย PIL
            image = Image.open(image_path)
            
            # ปรับขนาดให้พอดีกับ label
            image.thumbnail((350, 350), Image.Resampling.LANCZOS)
            
            # แปลงเป็น PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # แสดงรูป
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo  # เก็บ reference
            
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถแสดงรูปภาพได้: {str(e)}")
    
    # ==================== Single Image Save (ไม่ได้ใช้ในโหมดปัจจุบัน) ====================
    def save_single_image(self):
        """
        บันทึกรูปภาพเดี่ยวลงโฟลเดอร์ known_faces
        (ฟังก์ชันนี้ไว้สำหรับเลือกไฟล์และบันทึกทีละรูป)
        """
        if not self.selected_image_path:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกรูปภาพก่อน")
            return
        
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("คำเตือน", "กรุณากรอกชื่อหรือรหัสนักศึกษา")
            return
        
        # ดึงนามสกุลไฟล์
        _, ext = os.path.splitext(self.selected_image_path)
        if not ext:
            ext = ".jpg"
        
        # สร้างชื่อไฟล์ใหม่
        new_filename = f"{name}{ext}"
        destination = os.path.join(self.known_faces_dir, new_filename)
        
        # ตรวจสอบว่ามีไฟล์ซ้ำหรือไม่
        if os.path.exists(destination):
            response = messagebox.askyesno(
                "ไฟล์ซ้ำ",
                f"มีไฟล์ชื่อ '{new_filename}' อยู่แล้ว\nต้องการเขียนทับหรือไม่?"
            )
            if not response:
                return
        
        try:
            # คัดลอกไฟล์
            shutil.copy2(self.selected_image_path, destination)
            messagebox.showinfo("สำเร็จ", f"บันทึกรูปภาพ '{new_filename}' เรียบร้อย")
            
            # รีเซ็ต
            self.selected_image_path = None
            self.name_entry.delete(0, tk.END)
            self.image_label.config(
                image="",
                text="บันทึกสำเร็จ!\n\nเลือกรูปใหม่เพื่อเพิ่มต่อ"
            )
            
            # รีเฟรชรายการ
            self.load_existing_faces()
            self.status_label.config(text="บันทึกสำเร็จ")
            
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถบันทึกไฟล์ได้: {str(e)}")
    
    # ==================== Face Detection (Optional) ====================
    def detect_face(self, image_path):
        """
        ตรวจจับใบหน้าในรูปภาพ (ใช้ Haar Cascade)
        - ใช้ตรวจสอบว่ารูปมีใบหน้าหรือไม่
        - คืนค่า True ถ้าพบใบหน้า
        """
        try:
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            image = cv2.imread(image_path)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )
            
            return len(faces) > 0
            
        except Exception as e:
            print(f"Error detecting face: {e}")
            return True  # ถ้า error ให้ผ่านไป
    
    # ==================== List Management Functions ====================
    def load_existing_faces(self):
        """
        โหลดรายการรูปที่มีอยู่ในโฟลเดอร์ known_faces
        - อ่านไฟล์ .jpg, .jpeg, .png
        - แสดงใน Listbox
        - อัพเดทจำนวนรูปใน status bar
        """
        self.faces_listbox.delete(0, tk.END)
        
        if not os.path.exists(self.known_faces_dir):
            return
        
        files = [f for f in os.listdir(self.known_faces_dir)
                if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not files:
            self.faces_listbox.insert(tk.END, "ยังไม่มีรูปภาพ")
        else:
            for file in sorted(files):
                name = os.path.splitext(file)[0]
                self.faces_listbox.insert(tk.END, f"👤 {name}")
        
        self.status_label.config(text=f"📊 พบรูปภาพ {len(files)} รูปในระบบ")
    
    def delete_selected(self):
        """
        ลบรูปที่เลือกจาก Listbox
        - ยืนยันก่อนลบ
        - ลบไฟล์จากโฟลเดอร์
        - รีเฟรชรายการ
        """
        selection = self.faces_listbox.curselection()
        
        if not selection:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกรูปที่ต้องการลบ")
            return
        
        selected_text = self.faces_listbox.get(selection[0])
        
        if selected_text == "ยังไม่มีรูปภาพ":
            return
        
        # ดึงชื่อไฟล์
        name = selected_text.replace("👤 ", "")
        
        # หาไฟล์ที่ตรงกัน
        files = [f for f in os.listdir(self.known_faces_dir)
                if os.path.splitext(f)[0] == name]
        
        if not files:
            messagebox.showerror("ข้อผิดพลาด", "ไม่พบไฟล์")
            return
        
        file_path = os.path.join(self.known_faces_dir, files[0])
        
        response = messagebox.askyesno(
            "ยืนยันการลบ",
            f"ต้องการลบ '{files[0]}' หรือไม่?"
        )
        
        if response:
            try:
                os.remove(file_path)
                messagebox.showinfo("สำเร็จ", "ลบรูปภาพเรียบร้อย")
                self.load_existing_faces()
                self.status_label.config(text="ลบรูปภาพสำเร็จ")
            except Exception as e:
                messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถลบไฟล์ได้: {str(e)}")


# ==================== Main Function ====================
def main():
    """
    ฟังก์ชันหลักสำหรับรันโปรแกรม
    - สร้าง Tkinter root window
    - สร้าง AddFacesUI instance
    - เริ่ม mainloop
    """
    print("="*60)
    print("   โปรแกรมเพิ่มรูปภาพใบหน้า")
    print("   Add Faces UI - Face Recognition System")
    print("="*60)
    print("✅ รองรับการถ่ายรูปหลายคน (คนละ 10 รูป)")
    print("✅ UI สวยงาม ใช้งานง่าย")
    print("✅ เลือกไฟล์หรือถ่ายจากกล้องได้")
    print("="*60)
    print()
    
    root = tk.Tk()
    app = AddFacesUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
