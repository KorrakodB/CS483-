# import cv2
# import numpy as np
# import tkinter as tk
# from tkinter import ttk
# import threading
# import time
# from PIL import Image, ImageTk

# # โหลดโมเดล AI 3 ตัวเพื่อดักจับทุกมุม: หน้าตรง, หน้าข้างด้านซ้าย/ขวา
# face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
# profile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')

# class StreamGuard:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("StreamGuard – Ultimate Face Shield")
#         self.root.configure(bg="#0a0a0f")
#         self.root.geometry("1100x700")
#         self.root.resizable(True, True)

#         # ── Color Settings ──
#         self.BG, self.CARD, self.ACC = "#0a0a0f", "#111118", "#00f5a0"
#         self.ACC2, self.RED, self.TXT, self.DIM = "#7f5af0", "#ff4e6a", "#e8e8f0", "#44445a"

#         # ── State ──
#         self.running = False
#         self.cap = None
#         self.blur_strength = tk.IntVar(value=60)
#         self.blur_mode = tk.StringVar(value="pixelate")
#         self.current_frame = None

#         self._build_ui()

#     def _build_ui(self):
#         outer = tk.Frame(self.root, bg=self.BG)
#         outer.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

#         hdr = tk.Frame(outer, bg=self.BG)
#         hdr.pack(fill=tk.X, pady=(0, 12))
#         tk.Label(hdr, text="◈ STREAM GUARD", font=("Courier New", 22, "bold"), fg=self.ACC, bg=self.BG).pack(side=tk.LEFT)
#         self.status_dot = tk.Label(hdr, text="●  OFFLINE", font=("Courier New", 8), fg=self.RED, bg=self.BG)
#         self.status_dot.pack(side=tk.RIGHT, pady=4)

#         body = tk.Frame(outer, bg=self.BG)
#         body.pack(fill=tk.BOTH, expand=True)

#         # Video Frame
#         vid_frame = tk.Frame(body, bg=self.CARD, highlightthickness=1, highlightbackground=self.ACC2)
#         vid_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

#         self.canvas = tk.Label(vid_frame, bg="#05050a", text="[ NO SIGNAL ]", fg=self.DIM)
#         self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

#         # Controls
#         ctrl = tk.Frame(body, bg=self.CARD, width=240, highlightthickness=1, highlightbackground=self.DIM)
#         ctrl.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
#         ctrl.pack_propagate(False)

#         tk.Label(ctrl, text="▸ BLUR MODE", fg=self.ACC, bg=self.CARD).pack(anchor="w", padx=12, pady=10)
#         for t, v in [("Gaussian", "gaussian"), ("Pixelate", "pixelate"), ("Solid", "solid")]:
#             tk.Radiobutton(ctrl, text=t, variable=self.blur_mode, value=v, fg=self.TXT, bg=self.CARD, selectcolor=self.CARD).pack(anchor="w", padx=20)

#         tk.Label(ctrl, text="▸ BLUR STRENGTH", fg=self.ACC, bg=self.CARD).pack(anchor="w", padx=12, pady=15)
#         tk.Scale(ctrl, from_=5, to=99, variable=self.blur_strength, orient=tk.HORIZONTAL, bg=self.CARD, fg=self.TXT, troughcolor="#1e1e2e", highlightthickness=0).pack(fill=tk.X, padx=12)

#         self.btn_start = tk.Button(ctrl, text="▶ START STREAM", font=("Arial", 10, "bold"), fg="#0a0a0f", bg=self.ACC, bd=0, pady=12, command=self.toggle_stream)
#         self.btn_start.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=10)

#     def toggle_stream(self):
#         if self.running: self.stop_stream()
#         else: self.start_stream()

#     def start_stream(self):
#         self.cap = cv2.VideoCapture(0)
#         if not self.cap.isOpened(): return
#         self.running = True
#         self.btn_start.config(text="⏹ STOP STREAM", bg=self.RED)
#         self.status_dot.config(text="●  LIVE", fg=self.ACC)
#         threading.Thread(target=self._capture_loop, daemon=True).start()
#         self._update_gui_loop()

#     def stop_stream(self):
#         self.running = False
#         if self.cap: self.cap.release()
#         self.btn_start.config(text="▶ START STREAM", bg=self.ACC)
#         self.status_dot.config(text="●  OFFLINE", fg=self.RED)

#     def _capture_loop(self):
#         while self.running:
#             ret, frame = self.cap.read()
#             if not ret: break

#             frame = cv2.flip(frame, 1)
#             gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
#             # ตรวจจับหน้าตรง
#             faces = list(face_cascade.detectMultiScale(gray, 1.1, 5))
            
#             # ตรวจจับหน้าข้าง (Profile) - ลองทั้งสองฝั่ง (ปกติและ Mirror)
#             profiles = profile_cascade.detectMultiScale(gray, 1.1, 5)
#             faces.extend(profiles)
            
#             # กลับด้านภาพขาวดำเพื่อหาหน้าข้างอีกฝั่งหนึ่ง
#             gray_flipped = cv2.flip(gray, 1)
#             profiles_flipped = profile_cascade.detectMultiScale(gray_flipped, 1.1, 5)
#             for (x, y, w, h) in profiles_flipped:
#                 # คำนวณพิกัดกลับมาเป็นด้านปกติ
#                 faces.append((frame.shape[1] - x - w, y, w, h))

#             # ทำการเบลอตามพิกัดที่พบ
#             for (x, y, w, h) in faces:
#                 # ขยายพื้นที่เบลอ (Padding) เพื่อให้คลุมใบหูและไรผมตอนเอียงหน้า
#                 p = 0.25
#                 x1, y1 = max(0, x - int(w*p)), max(0, y - int(h*p))
#                 x2, y2 = min(frame.shape[1], x + w + int(w*p)), min(frame.shape[0], y + h + int(h*p))
                
#                 roi = frame[y1:y2, x1:x2]
#                 strength = self.blur_strength.get()
                
#                 if self.blur_mode.get() == "gaussian":
#                     k = strength * 2 + 1
#                     roi = cv2.GaussianBlur(roi, (k, k), 0)
#                 elif self.blur_mode.get() == "pixelate":
#                     sc = max(0.01, 1.0 - (strength/100))
#                     small = cv2.resize(roi, (0,0), fx=sc, fy=sc)
#                     roi = cv2.resize(small, (x2-x1, y2-y1), interpolation=cv2.INTER_NEAREST)
#                 else: roi[:] = (10, 10, 15)
                
#                 frame[y1:y2, x1:x2] = roi
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 245, 160), 2)

#             self.current_frame = frame

#     def _update_gui_loop(self):
#         if self.running and self.current_frame is not None:
#             cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
#             if cw > 10 and ch > 10:
#                 fh, fw = self.current_frame.shape[:2]
#                 # คำนวณ Aspect Ratio เพื่อให้หน้าไม่ยืด
#                 scale = min(cw/fw, ch/fh)
#                 nw, nh = int(fw * scale), int(fh * scale)
                
#                 resized = cv2.resize(self.current_frame, (nw, nh), interpolation=cv2.INTER_AREA)
#                 img = Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB))
#                 imgtk = ImageTk.PhotoImage(image=img)
#                 self.canvas.imgtk = imgtk
#                 self.canvas.config(image=imgtk, text="")
            
#         if self.running: self.root.after(15, self._update_gui_loop)

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = StreamGuard(root)
#     root.mainloop()
# ชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชช





# import cv2
# import numpy as np
# import tkinter as tk
# from PIL import Image, ImageTk
# import threading
# import time

# # ─────────────────────────────────────────
# #  StreamGuard Pro – Skin Segmentation & Blob Tracking
# #  (คพ. 483 | Image and Video Processing)
# # ─────────────────────────────────────────

# class StreamGuard:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("StreamGuard Pro – Skin Shield")
#         self.root.configure(bg="#0a0a0f")
#         self.root.geometry("1100x700")
        
#         self.BG, self.CARD, self.ACC = "#0a0a0f", "#111118", "#00f5a0"
#         self.ACC2, self.RED, self.TXT, self.DIM = "#7f5af0", "#ff4e6a", "#e8e8f0", "#44445a"

#         self.running = False
#         self.cap = None
#         self.blur_strength = tk.IntVar(value=65)
#         self.blur_mode = tk.StringVar(value="gaussian")
#         self.current_frame = None

#         self._build_ui()

#     def _build_ui(self):
#         outer = tk.Frame(self.root, bg=self.BG)
#         outer.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)
#         hdr = tk.Frame(outer, bg=self.BG)
#         hdr.pack(fill=tk.X, pady=(0, 12))
#         tk.Label(hdr, text="◈ STREAM GUARD PRO", font=("Courier New", 22, "bold"), fg=self.ACC, bg=self.BG).pack(side=tk.LEFT)
#         self.status_dot = tk.Label(hdr, text="●  LIVE", font=("Courier New", 8), fg=self.RED, bg=self.BG)
#         self.status_dot.pack(side=tk.RIGHT, pady=4)
        
#         body = tk.Frame(outer, bg=self.BG)
#         body.pack(fill=tk.BOTH, expand=True)
#         vid_frame = tk.Frame(body, bg=self.CARD, highlightthickness=1, highlightbackground=self.ACC2)
#         vid_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
#         self.canvas = tk.Label(vid_frame, bg="#05050a", text="[ NO SIGNAL ]", fg=self.DIM)
#         self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
#         ctrl = tk.Frame(body, bg=self.CARD, width=240, highlightthickness=1, highlightbackground=self.DIM)
#         ctrl.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
#         ctrl.pack_propagate(False)
        
#         tk.Label(ctrl, text="▸ BLUR MODE", fg=self.ACC, bg=self.CARD).pack(anchor="w", padx=12, pady=10)
#         for t, v in [("Gaussian", "gaussian"), ("Pixelate", "pixelate"), ("Solid", "solid")]:
#             tk.Radiobutton(ctrl, text=t, variable=self.blur_mode, value=v, fg=self.TXT, bg=self.CARD, selectcolor=self.CARD).pack(anchor="w", padx=20)
        
#         tk.Label(ctrl, text="▸ BLUR STRENGTH", fg=self.ACC, bg=self.CARD).pack(anchor="w", padx=12, pady=15)
#         tk.Scale(ctrl, from_=5, to=99, variable=self.blur_strength, orient=tk.HORIZONTAL, bg=self.CARD, fg=self.TXT, troughcolor="#1e1e2e", highlightthickness=0).pack(fill=tk.X, padx=12)
        
#         self.btn_start = tk.Button(ctrl, text="▶ START STREAM", font=("Arial", 10, "bold"), fg="#0a0a0f", bg=self.ACC, bd=0, pady=12, command=self.toggle_stream)
#         self.btn_start.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=10)

#     def toggle_stream(self):
#         if self.running: self.stop_stream()
#         else: self.start_stream()

#     def start_stream(self):
#         self.cap = cv2.VideoCapture(0)
#         if not self.cap.isOpened(): return
#         self.running = True
#         self.btn_start.config(text="⏹ STOP STREAM", bg=self.RED)
#         self.status_dot.config(text="●  LIVE", fg=self.ACC)
#         threading.Thread(target=self._capture_loop, daemon=True).start()
#         self._update_gui_loop()

#     def stop_stream(self):
#         self.running = False
#         if self.cap: self.cap.release()
#         self.btn_start.config(text="▶ START STREAM", bg=self.ACC)
#         self.status_dot.config(text="●  OFFLINE", fg=self.RED)

#     def _capture_loop(self):
#         while self.running:
#             ret, frame = self.cap.read()
#             if not ret: break
#             frame = cv2.flip(frame, 1)
#             h, w = frame.shape[:2]
            
#             # --- เทคนิค Skin Segmentation (YCbCr Color Space) ---
#             ycbcr = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
            
#             # กำหนดช่วงสีผิวคน (อ้างอิงตามทฤษฎี Image Processing)
#             lower_skin = np.array([0, 133, 77], dtype=np.uint8)
#             upper_skin = np.array([255, 173, 127], dtype=np.uint8)
            
#             # สร้าง Mask ของส่วนที่เป็นผิวหนัง
#             mask = cv2.inRange(ycbcr, lower_skin, upper_skin)
            
#             # ใช้ Morphology (Opening/Closing) เพื่อลบ Noise
#             kernel = np.ones((5,5), np.uint8)
#             mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
#             mask = cv2.dilate(mask, kernel, iterations=2)
            
#             # หาตำแหน่งกลุ่มก้อนสีผิว (Blob Detection)
#             contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
#             for contour in contours:
#                 area = cv2.contourArea(contour)
#                 if area > 4000: # กรองเฉพาะก้อนขนาดใหญ่ (คือหัวคน)
#                     x, y, fw, fh = cv2.boundingRect(contour)
                    
#                     # ขยายกรอบเบลอให้ครอบคลุมผมและไหล่ (Padding)
#                     pad = 0.2
#                     x1, y1 = max(0, x - int(fw*pad)), max(0, y - int(fh*pad))
#                     x2, y2 = min(w, x + fw + int(fw*pad)), min(h, y + fh + int(fh*pad))
                    
#                     roi = frame[y1:y2, x1:x2]
#                     if roi.size > 0:
#                         s = self.blur_strength.get()
#                         # ใช้ Gaussian Blur ที่แรงกว่าเดิมเพื่อความนิ่ง
#                         if self.blur_mode.get() == "gaussian":
#                             frame[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (s*2+1, s*2+1), 0)
#                         elif self.blur_mode.get() == "pixelate":
#                             sc = max(0.01, 1.0 - (s/100))
#                             small = cv2.resize(roi, (0,0), fx=sc, fy=sc)
#                             frame[y1:y2, x1:x2] = cv2.resize(small, (x2-x1, y2-y1), interpolation=cv2.INTER_NEAREST)
#                         else:
#                             frame[y1:y2, x1:x2] = (10, 10, 15)

#             self.current_frame = frame

#     def _update_gui_loop(self):
#         if self.running and self.current_frame is not None:
#             cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
#             if cw > 10 and ch > 10:
#                 fh, fw = self.current_frame.shape[:2]
#                 scale = min(cw/fw, ch/fh)
#                 nw, nh = int(fw * scale), int(fh * scale)
#                 resized = cv2.resize(self.current_frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
#                 img = Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB))
#                 imgtk = ImageTk.PhotoImage(image=img)
#                 self.canvas.imgtk = imgtk
#                 self.canvas.config(image=imgtk, text="")
#         if self.running: self.root.after(15, self._update_gui_loop)

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = StreamGuard(root)
#     root.mainloop()


# ชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชชช
import cv2
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk
import time

class StreamGuard:
    def __init__(self, root):
        self.root = root
        self.root.title("StreamGuard AI - Pure OpenCV Edition")
        self.root.configure(bg="#0a0a0f")
        self.root.geometry("1150x750")
        
        # --- ใช้ Haar Cascade มาตรฐาน (มีอยู่ใน OpenCV ทุกเครื่อง) ---
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # ใช้ LBPH สำหรับจำใบหน้า (เสถียรที่สุดใน OpenCV)
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            print("❌ Error: กรุณารัน 'pip install opencv-contrib-python' เพื่อใช้ตัวจำใบหน้า")
            
        self.cap = None
        self.running = False
        self.is_trained = False
        self.is_enrolling = False
        
        self._build_ui()

    def _build_ui(self):
        outer = tk.Frame(self.root, bg="#0a0a0f")
        outer.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)
        
        self.view_label = tk.Label(outer, bg="#05050a", highlightthickness=1, highlightbackground="#00f5a0")
        self.view_label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ctrl = tk.Frame(outer, bg="#111118", width=260)
        ctrl.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        self.status_lbl = tk.Label(ctrl, text="STATUS: READY", fg="#7f5af0", bg="#111118", font=("Arial", 10, "bold"))
        self.status_lbl.pack(pady=20)

        tk.Button(ctrl, text="สแกนหน้าเจ้าของ", bg="#7f5af0", fg="white", pady=10, 
                  command=self.start_enroll).pack(fill=tk.X, padx=20)
        
        self.btn_main = tk.Button(ctrl, text="▶ START STREAM", bg="#00f5a0", pady=15, 
                                  font=("Arial", 10, "bold"), command=self.toggle_camera)
        self.btn_main.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=15)

    def toggle_camera(self):
        if not self.running:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                self.running = True
                self.btn_main.config(text="⏹ STOP", bg="#ff4e6a")
                self.update_loop()
        else:
            self.running = False
            if self.cap: self.cap.release()
            self.btn_main.config(text="▶ START STREAM", bg="#00f5a0")

    def start_enroll(self):
        if self.running:
            self.is_enrolling = True
            self.status_lbl.config(text="SCANNING...", fg="#ff4e6a")
            self.enroll_data = []

    def update_loop(self):
        if not self.running: return

        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # ปรับแสงให้มาตรฐาน (ป้องกันปัญหาแสงเปลี่ยนแล้วจำหน้าไม่ได้)
            gray = cv2.equalizeHist(gray)
            
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            out_frame = frame.copy()

            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                face_roi_resized = cv2.resize(face_roi, (200, 200))
                
                if self.is_enrolling:
                    self.enroll_data.append(face_roi_resized)
                    if len(self.enroll_data) >= 30:
                        self.recognizer.train(self.enroll_data, np.array([0]*len(self.enroll_data)))
                        self.is_trained = True
                        self.is_enrolling = False
                        self.status_lbl.config(text="IDENTITY LOCKED", fg="#00f5a0")
                
                is_owner = False
                if self.is_trained and not self.is_enrolling:
                    # ตรวจสอบความเหมือน (Confidence)
                    # ยิ่งน้อยยิ่งเหมือน (0 คือเหมือนเป๊ะ)
                    label, confidence = self.recognizer.predict(face_roi_resized)
                    if confidence < 85: # ปรับค่านี้เพื่อจูนความแม่นยำ
                        is_owner = True
                
                if not is_owner:
                    # เบลอคนอื่น
                    roi = out_frame[y:y+h, x:x+w]
                    if roi.size > 0:
                        out_frame[y:y+h, x:x+w] = cv2.GaussianBlur(roi, (99, 99), 0)

            img = ImageTk.PhotoImage(image=Image.fromarray(cv2.cvtColor(out_frame, cv2.COLOR_BGR2RGB)))
            self.view_label.imgtk = img
            self.view_label.config(image=img)

        self.root.after(10, self.update_loop)

if __name__ == "__main__":
    app = StreamGuard(tk.Tk())
    app.root.mainloop()