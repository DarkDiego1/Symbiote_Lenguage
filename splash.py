import os
import tkinter as tk

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "symbiote_logo.png")


class Splash:
    def __init__(self, root):
        self.w = tk.Toplevel(root)
        self.w.overrideredirect(True)
        self.w.configure(bg="#e1e1e6")
        objetivo = 680
        if Image is not None:
            im = Image.open(RUTA)
            alto = objetivo * im.height // im.width if im.width > 0 else 340
            self.img = ImageTk.PhotoImage(im.resize((objetivo, alto), Image.LANCZOS))
        else:
            im = tk.PhotoImage(file=RUTA)
            self.img = im.zoom(2, 2).subsample(3, 3) if im.width() > 0 else im
        raiz = tk.Frame(self.w, bg="white")
        raiz.pack(padx=1, pady=1)
        tk.Label(raiz, image=self.img, bg="white", bd=0).pack(padx=45, pady=45)
        self.w.update_idletasks()
        x = (self.w.winfo_screenwidth() - self.w.winfo_reqwidth()) // 2
        y = (self.w.winfo_screenheight() - self.w.winfo_reqheight()) // 2
        self.w.geometry("+%d+%d" % (max(x, 0), max(y, 0)))

    def mostrar(self, ms, alTerminar):
        self.w.update()
        self.w.after(ms, lambda: self.cerrar(alTerminar))

    def cerrar(self, alTerminar):
        self.w.destroy()
        alTerminar()