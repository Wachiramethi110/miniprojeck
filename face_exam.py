"""
ระบบเช็คชื่ออัจฉริยะด้วยโปรแกรมจดจำใบหน้า (Face Recognition)
โดยใช้ OpenCV
รองรับภาษาไทยด้วย PIL

ไลบรารี่ที่ใช้:
- cv2 (OpenCV): ประมวลผลภาพ, ตรวจจับใบหน้า, จดจำใบหน้า
- numpy: จัดการข้อมูล array สำหรับการเทรนโมเดล
- PIL (Pillow): แสดงข้อความภาษาไทยบนภาพ
- os, pathlib: จัดการไฟล์และโฟลเดอร์
"""

# ==================== Import Libraries ====================
import cv2              # OpenCV - ประมวลผลภาพและวิดีโอ
import numpy as np      # NumPy - จัดการข้อมูล array
import os               # จัดการไฟล์และโฟลเดอร์
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont  # Pillow - รองรับภาษาไทย

class FaceRecognitionSystem:
    def __init__(self, known_faces_dir="known_faces"):
        """
        เริ่มต้นระบบจดจำใบหน้า
        
        Args:
            known_faces_dir: โฟลเดอร์ที่เก็บรูปใบหน้าที่รู้จัก
        """
        self.known_faces_dir = known_faces_dir
        self.known_face_images = []
        self.known_face_names = []
        
        # โหลด Haar Cascade สำหรับตรวจจับใบหน้า
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # สร้าง LBPH Face Recognizer
        self.face_recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        # โหลดฟอนต์สำหรับภาษาไทย
        self.font = self.load_thai_font()
        
        self.load_known_faces()
    
    def load_thai_font(self, font_size=20):
        """โหลดฟอนต์ที่รองรับภาษาไทย"""
        try:
            # ลองใช้ฟอนต์ Windows ที่รองรับภาษาไทย
            font_paths = [
                "C:/Windows/Fonts/THSarabunNew.ttf",
                "C:/Windows/Fonts/Angsana.ttc",
                "C:/Windows/Fonts/cordia.ttc",
                "C:/Windows/Fonts/Arial.ttf",
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, font_size)
            
            # ถ้าไม่เจอใช้ฟอนต์ default
            return ImageFont.load_default()
        except:
            return ImageFont.load_default()
    
    def put_thai_text(self, img, text, position, font, color=(255, 255, 255)):
        """
        เขียนข้อความภาษาไทยบนภาพ
        
        Args:
            img: ภาพ OpenCV (BGR)
            text: ข้อความที่ต้องการเขียน
            position: ตำแหน่ง (x, y)
            font: ฟอนต์ PIL
            color: สี (B, G, R)
        
        Returns:
            ภาพที่เขียนข้อความแล้ว
        """
        # แปลง OpenCV image (BGR) เป็น PIL image (RGB)
        img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img_pil)
        
        # แปลงสีจาก BGR เป็น RGB
        color_rgb = (color[2], color[1], color[0])
        
        # เขียนข้อความ
        draw.text(position, text, font=font, fill=color_rgb)
        
        # แปลงกลับเป็น OpenCV image
        return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
        
    def load_known_faces(self):
        """
        โหลดรูปภาพจากโฟลเดอร์ known_faces และเทรนโมเดล
        """
        print("🔄 กำลังโหลดข้อมูลใบหน้า...")
        
        # ตรวจสอบว่ามีโฟลเดอร์หรือไม่
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            print(f"⚠️  สร้างโฟลเดอร์ {self.known_faces_dir} แล้ว")
            print(f"   กรุณาใส่รูปภาพใบหน้าในโฟลเดอร์นี้ (ตั้งชื่อไฟล์ตามรหัสนักศึกษา)")
            return
        
        # อ่านไฟล์รูปภาพทั้งหมด
        image_files = [f for f in os.listdir(self.known_faces_dir) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            print(f"⚠️  ไม่พบรูปภาพในโฟลเดอร์ {self.known_faces_dir}")
            print(f"   กรุณาใส่รูปภาพใบหน้า (นามสกุล .jpg, .jpeg, .png)")
            return
        
        faces = []
        labels = []
        
        # โหลดแต่ละรูปและตรวจจับใบหน้า
        for idx, image_file in enumerate(image_files):
            image_path = os.path.join(self.known_faces_dir, image_file)
            
            try:
                # อ่านรูปภาพ
                image = cv2.imread(image_path)
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                
                # ตรวจจับใบหน้า
                detected_faces = self.face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )
                
                if len(detected_faces) > 0:
                    # ใช้ใบหน้าแรกที่เจอ
                    (x, y, w, h) = detected_faces[0]
                    face_roi = gray[y:y+h, x:x+w]
                    
                    # ปรับขนาดให้เท่ากัน
                    face_roi = cv2.resize(face_roi, (200, 200))
                    
                    faces.append(face_roi)
                    labels.append(idx)
                    
                    # ใช้ชื่อไฟล์ (ไม่รวมนามสกุล) เป็นชื่อ/รหัสนักศึกษา
                    name = os.path.splitext(image_file)[0]
                    self.known_face_names.append(name)
                    
                    print(f"✅ โหลด: {name}")
                else:
                    print(f"⚠️  ไม่พบใบหน้าในรูป: {image_file}")
                    
            except Exception as e:
                print(f"❌ ไม่สามารถโหลด {image_file}: {str(e)}")
        
        # เทรนโมเดล
        if len(faces) > 0:
            self.face_recognizer.train(faces, np.array(labels))
            print(f"\n📊 โหลดข้อมูลเสร็จสิ้น: {len(self.known_face_names)} คน")
            print(f"   รายชื่อ: {', '.join(self.known_face_names)}\n")
        else:
            print("\n⚠️  ไม่มีข้อมูลใบหน้าที่ใช้งานได้")
    
    def calculate_similarity(self, confidence):
        """
        คำนวณความคล้ายคลึงเป็นเปอร์เซ็นต์จาก confidence ของ LBPH
        
        Args:
            confidence: ค่า confidence จาก LBPH (ยิ่งน้อยยิ่งคล้าย, 0 = เหมือนกันทุกอย่าง)
            
        Returns:
            ความคล้ายคลึงเป็น % (0-100)
        """
        # LBPH confidence: ค่าต่ำ = คล้ายมาก, ค่าสูง = ไม่คล้าย
        # แปลงเป็น similarity percentage (0-100)
        # ถ้า confidence < 50 = คล้ายมาก (>80%)
        # ถ้า confidence > 100 = ไม่คล้าย (<50%)
        
        if confidence < 50:
            similarity = 100 - (confidence * 0.4)  # 0-50 -> 100-80%
        elif confidence < 100:
            similarity = 80 - ((confidence - 50) * 0.6)  # 50-100 -> 80-50%
        else:
            similarity = max(0, 50 - ((confidence - 100) * 0.5))  # >100 -> <50%
        
        return max(0, min(100, similarity))
    
    def run(self):
        """
        เริ่มต้นระบบจดจำใบหน้าแบบ real-time
        """
        if not self.known_face_names:
            print("❌ ไม่มีข้อมูลใบหน้าในระบบ กรุณาเพิ่มรูปภาพในโฟลเดอร์ known_faces/")
            return
        
        print("🎥 เปิดกล้อง...")
        print("📌 กด 'q' หรือ 'ESC' เพื่อออกจากโปรแกรม\n")
        
        # เปิดกล้อง (0 = กล้องหลัก)
        video_capture = cv2.VideoCapture(0)
        
        if not video_capture.isOpened():
            print("❌ ไม่สามารถเปิดกล้องได้")
            return
        
        # ตั้งค่าความละเอียดกล้อง
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        while True:
            # อ่านภาพจากกล้อง
            ret, frame = video_capture.read()
            
            if not ret:
                print("❌ ไม่สามารถอ่านภาพจากกล้องได้")
                break
            
            # แปลงเป็น grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # ตรวจจับใบหน้า
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # ประมวลผลแต่ละใบหน้าที่เจอ
            for (x, y, w, h) in faces:
                # ดึง ROI ของใบหน้า
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))
                
                # จดจำใบหน้า
                try:
                    label, confidence = self.face_recognizer.predict(face_roi)
                    
                    # คำนวณความคล้ายคลึง
                    similarity = self.calculate_similarity(confidence)
                    
                    # ถ้าความคล้ายคลึง > 60% ถือว่าจับคู่สำเร็จ
                    if similarity > 60:
                        name = self.known_face_names[label]
                        box_color = (0, 255, 0)  # เขียว
                    else:
                        name = "ไม่รู้จัก"
                        box_color = (0, 0, 255)  # แดง
                        
                except:
                    name = "ไม่รู้จัก"
                    similarity = 0
                    box_color = (0, 0, 255)  # แดง
                
                # วาดกรอบรอบใบหน้า
                cv2.rectangle(frame, (x, y), (x+w, y+h), box_color, 3)
                
                # วาดพื้นหลังสำหรับข้อความแบบโค้งมน
                overlay = frame.copy()
                cv2.rectangle(overlay, (x, y+h-40), (x+w, y+h), box_color, -1)
                cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
                
                # เขียนชื่อและความคล้ายคลึงด้วยฟอนต์ไทย
                text = f"{name} ({similarity:.1f}%)"
                frame = self.put_thai_text(frame, text, (x+8, y+h-32), self.font, (255, 255, 255))
            
            # แสดงจำนวนใบหน้าที่ตรวจจับได้ (ภาษาไทย)
            info_text = f"ตรวจพบใบหน้า: {len(faces)} คน"
            frame = self.put_thai_text(frame, info_text, (10, 10), self.font, (0, 255, 0))
            
            # แสดงคำแนะนำ (ภาษาไทย)
            help_text = "กด 'q' หรือ 'ESC' เพื่อออก"
            frame = self.put_thai_text(frame, help_text, (10, frame.shape[0] - 30), self.font, (255, 255, 255))
            
            # แสดงผล
            cv2.imshow('Face Recognition Attendance System', frame)
            
            # ตรวจจับการกดปุ่ม
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:  # 'q' หรือ ESC
                print("\n👋 ปิดโปรแกรม...")
                break
        
        # ปิดกล้องและหน้าต่าง
        video_capture.release()
        cv2.destroyAllWindows()
        print("✅ ปิดโปรแกรมเรียบร้อย")


def main():
    """
    ฟังก์ชันหลักสำหรับรันโปรแกรม
    """
    print("=" * 60)
    print("   ระบบเช็คชื่ออัจฉริยะด้วยโปรแกรมจดจำใบหน้า")
    print("   Face Recognition Attendance System")
    print("=" * 60)
    print()
    
    # สร้างระบบจดจำใบหน้า
    face_system = FaceRecognitionSystem(known_faces_dir="known_faces")
    
    # เริ่มต้นระบบ
    face_system.run()


if __name__ == "__main__":
    main()
