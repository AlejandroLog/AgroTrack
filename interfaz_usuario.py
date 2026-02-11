import tkinter as tk
from tkinter import messagebox, ttk
import cv2
from PIL import Image, ImageTk
import threading
import random
import time

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class AgroTrackUX:
    def __init__(self, root):
        self.root = root
        self.root.title("AGROTRACK IA | Smart Harvest System")

        # 🔥 PANTALLA GRANDE
        self.root.state("zoomed")
        self.root.configure(bg="#eef2f3")

        # -------- CONFIG --------
        self.ip_celular = "10.186.133.13"
        self.url_stream = f"http://{self.ip_celular}:8080/video"

        self.running = True
        self.scanning = False

        # -------- DATA --------
        self.total_maduros = 0
        self.peso_total_kg = 0.0
        self.cajas_estimadas = 0

        self.hist_maduros = []
        self.hist_peso = []
        self.hist_cajas = []

        # -------- COLORES --------
        self.primary = "#1b5e20"
        self.dark = "#263238"
        self.accent = "#66bb6a"

        # -------- SIDEBAR --------
        self.sidebar = tk.Frame(root, bg=self.dark, width=220)
        self.sidebar.pack(side="left", fill="y")

        tk.Label(
            self.sidebar,
            text="AGROTRACK IA",
            font=("Segoe UI", 18, "bold"),
            bg=self.dark,
            fg=self.accent,
            pady=30
        ).pack()

        # -------- CONTENIDO --------
        self.content = tk.Frame(root, bg="#eef2f3")
        self.content.pack(side="right", fill="both", expand=True)

        self.header = tk.Frame(self.content, bg="white", height=60)
        self.header.pack(fill="x")

        tk.Label(
            self.header,
            text="Sistema Inteligente de Predicción de Cosecha",
            font=("Segoe UI", 14),
            bg="white"
        ).pack(side="left", padx=20)

        # -------- NOTEBOOK --------
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_dashboard = tk.Frame(self.notebook, bg="#eef2f3")
        self.tab_analitica = tk.Frame(self.notebook, bg="#eef2f3")

        self.notebook.add(self.tab_dashboard, text="🏠 Dashboard")
        self.notebook.add(self.tab_analitica, text="📊 Analítica")

        self.build_dashboard()
        self.build_analitica()

        self.root.after(1000, self.iniciar_video)

    # ================= DASHBOARD =================
    def build_dashboard(self):
        main = tk.Frame(self.tab_dashboard, bg="#eef2f3")
        main.pack(fill="both", expand=True, padx=15, pady=10)

        left = tk.Frame(main, bg="#eef2f3", width=700)
        left.pack(side="left", fill="y", padx=10)

        right = tk.Frame(main, bg="#eef2f3")
        right.pack(side="right", fill="both", expand=True, padx=10)

        # ---- VIDEO CON CONTENEDOR ----
        video_container = tk.Frame(left, bg="black", height=520)
        video_container.pack(fill="x", pady=10)
        video_container.pack_propagate(False)

        self.video_label = tk.Label(
            video_container,
            bg="black",
            fg="white",
            text="CONECTANDO A CÁMARA",
            font=("Segoe UI", 14)
        )
        self.video_label.pack(fill="both", expand=True)

        # ---- CONTROLES ----
        self.btn_start = tk.Button(
            left,
            text="▶ INICIAR ESCANEO",
            command=self.iniciar_escaneo,
            bg=self.primary,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            width=30,
            height=2,
            bd=0
        )
        self.btn_start.pack(pady=5)

        self.btn_stop = tk.Button(
            left,
            text="⏹ FINALIZAR",
            command=self.detener_escaneo,
            bg="#c62828",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=30,
            height=2,
            bd=0,
            state="disabled"
        )
        self.btn_stop.pack()

        self.progress = ttk.Progressbar(left, length=500)
        self.progress.pack(pady=15)

        # ---- KPIs ----
        cards = tk.Frame(right, bg="#eef2f3")
        cards.pack(fill="x", pady=10)

        self.card_estado = self.create_card(cards, "ESTADO", "LISTO", self.primary)
        self.card_jitomates = self.create_card(cards, "JITOMATES", "0", "#2e7d32")
        self.card_peso = self.create_card(cards, "PESO (kg)", "0.0", "#0277bd")
        self.card_cajas = self.create_card(cards, "CAJAS 10kg", "0", "#f9a825")

    # ================= ANALITICA =================
    def build_analitica(self):
        tk.Label(
            self.tab_analitica,
            text="Análisis de Cosecha en Tiempo Real",
            font=("Segoe UI", 16, "bold"),
            bg="#eef2f3"
        ).pack(pady=10)

        self.fig = Figure(figsize=(11, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.tab_analitica)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=10)

    # ================= VIDEO =================
    def iniciar_video(self):
        threading.Thread(target=self.actualizar_video, daemon=True).start()

    def actualizar_video(self):
        cap = cv2.VideoCapture(self.url_stream)
        while self.running:
            ret, frame = cap.read()
            if ret:
                frame = cv2.resize(frame, (960, 600))
                img = ImageTk.PhotoImage(
                    Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                )
                self.video_label.config(image=img, text="")
                self.video_label.image = img
            time.sleep(0.03)

    # ================= ESCANEO =================
    def iniciar_escaneo(self):
        self.scanning = True
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.progress["value"] = 0
        self.card_estado.config(text="ESCANEANDO", fg="#f9a825")
        threading.Thread(target=self.simular_escaneo, daemon=True).start()

    def simular_escaneo(self):
        for i in range(100):
            if not self.scanning:
                break

            time.sleep(0.12)
            nuevos = random.randint(0, 3)
            self.total_maduros += nuevos

            for _ in range(nuevos):
                self.peso_total_kg += random.uniform(0.1, 0.15)

            self.cajas_estimadas = int(self.peso_total_kg // 10)

            self.hist_maduros.append(self.total_maduros)
            self.hist_peso.append(self.peso_total_kg)
            self.hist_cajas.append(self.cajas_estimadas)

            self.card_jitomates.config(text=str(self.total_maduros))
            self.card_peso.config(text=f"{self.peso_total_kg:.2f}")
            self.card_cajas.config(text=str(self.cajas_estimadas))
            self.progress["value"] = i + 1

            self.actualizar_grafica()

        self.detener_escaneo()

    def detener_escaneo(self):
        self.scanning = False
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.card_estado.config(text="FINALIZADO", fg=self.primary)
        self.exportar_reporte()

    # ================= GRAFICA =================
    def actualizar_grafica(self):
        self.ax.clear()
        self.ax.plot(self.hist_maduros, label="Jitomates", linewidth=2)
        self.ax.plot(self.hist_peso, label="Peso (kg)", linewidth=2)
        self.ax.plot(self.hist_cajas, label="Cajas", linewidth=2)
        self.ax.set_title("Evolución de la Cosecha")
        self.ax.set_xlabel("Tiempo")
        self.ax.legend()
        self.canvas.draw()

    # ================= UI =================
    def create_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg="white", padx=15, pady=15)
        card.pack(side="left", expand=True, fill="both", padx=8)

        tk.Label(card, text=title, bg="white", fg="#90a4ae").pack()
        lbl = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg=color
        )
        lbl.pack()
        return lbl

    # ================= REPORTE =================
    def exportar_reporte(self):
        messagebox.showinfo(
            "Reporte IA",
            f"Jitomates maduros: {self.total_maduros}\n"
            f"Peso estimado: {self.peso_total_kg:.2f} kg\n"
            f"Cajas posibles: {self.cajas_estimadas}\n\n"
            f"Recomendación:\nCosecha óptima."
        )


if __name__ == "__main__":
    root = tk.Tk()
    AgroTrackUX(root)
    root.mainloop()