import os
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, filedialog

import Cuadruples
from Traductor import traducir
from parser import Parser
from lexer import Lexer
from semantico import Semantico
from tokens import T

ACC = "#8661ff"
ACC2 = "#23c4aa"
OK = "#46c378"
BAD = "#e1554b"

OSCURO = dict(
    bgBase="#18191e", bgPanel="#1f2127", bgCard="#25272e", bgEditor="#1b1c22",
    bgRowA="#212329", bgRowB="#262830", bgHeader="#1d1e24", textPri="#e4e5ea",
    textMut="#8c8f99", textCode="#dcdee4", divider="#30323a", borde="#34363f",
    selBg="#463a78", errBg="#302022", errFg="#eb6e64", warnFg="#e6aa50",
)

CLARO = dict(
    bgBase="#f5f5f8", bgPanel="#ffffff", bgCard="#ffffff", bgEditor="#fafafc",
    bgRowA="#ffffff", bgRowB="#f6f6fa", bgHeader="#ffffff", textPri="#1e2026",
    textMut="#6e727c", textCode="#23252c", divider="#e4e5eb", borde="#dee0e6",
    selBg="#e4dcfa", errBg="#fdeceb", errFg="#c8372d", warnFg="#b9780f",
)

CATS_OSC = {
    "Entrada": ACC, "Palabra clave": "#d2aa3c", "Tipo de dato": ACC2,
    "Literal booleana": "#b482f0", "Literal entera": "#5aa5e6", "Literal decimal": "#5ac8e6",
    "Literal cadena": "#dcaa3c", "Identificador": "#82e196", "Operador aritmetico": "#e6963c",
    "Operador de asignacion": "#e6643c", "Operador relacional": "#f082aa", "Operador logico": "#aa8cf0",
    "Delimitador": "#7d9b96", "Arreglo": "#a587e1", "Error lexico": BAD,
}

CATS_CLA = {
    "Entrada": ACC, "Palabra clave": "#966905", "Tipo de dato": ACC2,
    "Literal booleana": "#783cc3", "Literal entera": "#1e5fb4", "Literal decimal": "#197db4",
    "Literal cadena": "#a56e05", "Identificador": "#1e8737", "Operador aritmetico": "#af5a05",
    "Operador de asignacion": "#b4370a", "Operador relacional": "#b43764", "Operador logico": "#6941be",
    "Delimitador": "#41645f", "Arreglo": "#694bb4", "Error lexico": BAD,
}

EJEMPLO = (
    "ITS DANGEROUS TO GO ALONE, TAKE THIS\n"
    "{\n"
    "    let total be int = 0;\n"
    "    let contador be int = 3;\n"
    "    let msg be string;\n\n"
    "    for i in 1 to 5 {\n"
    "        total = total + i;\n"
    "    }\n\n"
    "    while (contador > 0) {\n"
    "        total = total + contador;\n"
    "        contador = contador - 1;\n"
    "    }\n\n"
    "    if (total > 15) {\n"
    "        emit(\"Puntaje alto: \");\n"
    "    } else {\n"
    "        emit(\"Sigue intentando: \");\n"
    "    }\n\n"
    "    msg = total as string;\n"
    "    emit(msg + \" puntos\");\n"
    "}\n"
)

GUIA = (
    "SYMBIOTE — GUIA RAPIDA\n"
    "══════════════════════\n\n"
    "INICIO DE PROGRAMA\n──────────────────\n"
    "  ITS DANGEROUS TO GO ALONE, TAKE THIS\n"
    "  { ...todo el programa va aqui... }\n\n"
    "VARIABLES\n─────────\n"
    "  let nombre be tipo;\n"
    "  let nombre be tipo = valor;\n\n"
    "TIPOS\n─────\n"
    "  int      entero\n"
    "  float    decimal\n"
    "  string   cadena\n"
    "  bool     true / false\n\n"
    "CONTROL DE FLUJO\n────────────────\n"
    "  if (cond) { ... } else { ... }\n"
    "  while (cond) { ... }\n"
    "  for i in inicio to fin { ... }   (incluye fin, i ya es int)\n\n"
    "ENTRADA Y SALIDA\n────────────────\n"
    "  in(variable);\n"
    "  emit(expresion);\n\n"
    "OPERADORES\n──────────\n"
    "  + - * /       aritmeticos\n"
    "  = == !=       asignacion / igualdad\n"
    "  < > <= >=     comparacion\n"
    "  && || !       logicos\n\n"
    "CONVERSION DE TIPOS (CAST)\n──────────────────────────\n"
    "  int -> float         se hace sola (cast implicito)\n"
    "  cualquier otro caso  hay que pedirlo con 'as'\n"
    "  destino = valor as tipo;\n"
    "  ejemplo: msg = total as string;\n\n"
    "COMENTARIOS\n───────────\n"
    "  // texto hasta fin de linea\n\n"
    "FASES DEL COMPILADOR\n────────────────────\n"
    "  Lexico       convierte el texto en tokens\n"
    "  Sintactico   valida la gramatica y arma el AST\n"
    "  Semantico    revisa declaraciones y compatibilidad de tipos\n"
    "  Cuadruplos   genera el codigo intermedio en la tabla derecha\n"
    "  Traductor    al guardar genera tambien el archivo .cpp en\n"
    "               la misma carpeta y con el mismo nombre\n\n"
    "ERRORES\n───────\n"
    "  Todos los errores aparecen en la terminal inferior,\n"
    "  cada uno con el codigo de la fase donde ocurrio:\n"
    "  nope 601   error lexico\n"
    "  nope 602   error sintactico\n"
    "  nope 603   error semantico\n\n"
    "ATAJOS\n──────\n"
    "  F5   analiza el codigo, muestra errores en la terminal\n"
    "       inferior y genera los cuadruplos si no hay errores\n"
)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)


def mezcla(fg, bg, a):
    f = rgb(fg)
    b = rgb(bg)
    return hexc([b[i] + (f[i] - b[i]) * a / 255.0 for i in range(3)])


def brillo(h):
    return hexc([min(255, v / 0.7) if v else 0 for v in rgb(h)])


def oscuro_(h):
    return hexc([v * 0.7 for v in rgb(h)])


def rect_red(cv, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


class Boton(tk.Canvas):
    def __init__(self, master, txt, cmd, fuente, bg, fg, bd, fondo, tip=None):
        w = fuente.measure(txt) + 28
        super().__init__(master, width=w, height=32, bg=fondo, highlightthickness=0, cursor="hand2")
        self.txt = txt
        self.cmd = cmd
        self.fuente = fuente
        self.bg = bg
        self.fg = fg
        self.bd = bd
        self.w = w
        self.dibujar(bg)
        self.bind("<ButtonPress-1>", lambda e: self.dibujar(oscuro_(self.bg)))
        self.bind("<ButtonRelease-1>", self.soltar)

    def dibujar(self, relleno):
        self.delete("all")
        rect_red(self, 1, 1, self.w - 1, 31, 8, fill=relleno, outline=self.bd)
        self.create_text(self.w / 2, 16, text=self.txt, font=self.fuente, fill=self.fg)

    def soltar(self, e):
        self.dibujar(self.bg)
        if 0 <= e.x <= self.w and 0 <= e.y <= 32:
            self.cmd()


class Tabla(tk.Frame):
    COLS = [("Linea", 50), ("Col", 50), ("Lexema", 160), ("Token", 140), ("Categoria", 150)]
    AH = 24
    HH = 28

    def __init__(self, master, app):
        super().__init__(master, bg=app.c["bgCard"])
        self.app = app
        self.filas = []
        self.sel = None
        self.cv = tk.Canvas(self, bg=app.c["bgCard"], highlightthickness=0)
        self.sb = app.barra(self, self.cv.yview)
        self.cv.configure(yscrollcommand=self.sb.set)
        self.sb.pack(side="right", fill="y")
        self.cv.pack(side="left", fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.dibujar())
        self.cv.bind("<Button-1>", self.click)
        self.cv.bind("<MouseWheel>", self.rueda)
        self.cv.bind("<Button-4>", self.rueda)
        self.cv.bind("<Button-5>", self.rueda)

    def cortar(self, v, w):
        f = self.app.f_tabla
        if f.measure(v) <= w:
            return v
        while v and f.measure(v + "…") > w:
            v = v[:-1]
        return v + "…"

    def rueda(self, e):
        d = -1 if (e.num == 4 or getattr(e, "delta", 0) > 0) else 1
        self.cv.yview_scroll(d * 3, "units")

    def poner(self, filas):
        self.filas = filas
        self.sel = None
        self.dibujar()
        self.cv.yview_moveto(0)

    def click(self, e):
        y = self.cv.canvasy(e.y) - self.HH
        i = int(y // self.AH) if y >= 0 else None
        self.sel = i if i is not None and 0 <= i < len(self.filas) else None
        self.dibujar()

    def dibujar(self):
        a = self.app
        c = a.c
        cv = self.cv
        cv.delete("all")
        cv.configure(bg=c["bgCard"])
        ancho = max(cv.winfo_width(), 300)
        base = sum(w for _, w in self.COLS)
        cols = [(n, w * ancho / base) for n, w in self.COLS]
        total_h = self.HH + self.AH * len(self.filas)
        cv.configure(scrollregion=(0, 0, ancho, max(total_h, cv.winfo_height())))
        cv.create_rectangle(0, 0, ancho, self.HH, fill=c["bgPanel"], outline="")
        x = 0
        for n, w in cols:
            cv.create_text(x + 10, self.HH / 2, text=n, anchor="w", font=a.f_uib, fill=c["textMut"])
            x += w
        paleta = CATS_OSC if a.oscuro else CATS_CLA
        for i, fila in enumerate(self.filas):
            y = self.HH + i * self.AH
            sel = i == self.sel
            bg = c["selBg"] if sel else (c["bgRowA"] if i % 2 == 0 else c["bgRowB"])
            cv.create_rectangle(0, y, ancho, y + self.AH, fill=bg, outline="")
            x = 0
            for j, (n, w) in enumerate(cols):
                v = str(fila[j])
                if n == "Categoria":
                    base = paleta.get(v, c["textMut"])
                    tw = a.f_badge.measure(v) + 16
                    bx = x + (w - tw) / 2
                    relleno = mezcla(base, bg, 32 if a.oscuro else 45)
                    borde = mezcla(base, bg, 130 if a.oscuro else 180)
                    rect_red(cv, bx, y + 3, bx + tw, y + self.AH - 3, 7, fill=relleno, outline=borde)
                    txt = brillo(base) if a.oscuro else oscuro_(base)
                    cv.create_text(bx + tw / 2, y + self.AH / 2, text=v, font=a.f_badge, fill=txt)
                else:
                    cv.create_text(x + 10, y + self.AH / 2, text=self.cortar(v, w - 14), anchor="w",
                                   font=a.f_tabla, fill="#ffffff" if sel else c["textPri"])
                x += w


class TablaCuad(Tabla):
    COLS = [("Idx", 45), ("Etiqueta", 85), ("Operacion", 95), ("Arg1", 130), ("Arg2", 110), ("Resultado", 110)]


class Gui:
    def __init__(self, root):
        self.root = root
        self.oscuro = True
        self.c = OSCURO
        self.codigo_cpp = None
        self.winGuia = None
        self._ultimas_cuads = []
        self._ultimo_err_txt = "Listo. Presiona Analizar (F5) para compilar."
        self._ultimo_err_tipo = "mut"
        root.title("Symbiote — Compilador")
        root.geometry("1320x820")
        root.minsize(1040, 680)
        self.centrar()
        fams = set(tkfont.families())
        sans = next((f for f in ("Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans") if f in fams), "TkDefaultFont")
        mono = next((f for f in ("Consolas", "Menlo", "DejaVu Sans Mono", "Courier New") if f in fams), "TkFixedFont")
        self.f_title = tkfont.Font(family=sans, size=-21, weight="bold")
        self.f_sub = tkfont.Font(family=sans, size=-11)
        self.f_ui = tkfont.Font(family=sans, size=-12)
        self.f_uib = tkfont.Font(family=sans, size=-12, weight="bold")
        self.f_code = tkfont.Font(family=mono, size=-14)
        self.f_tabla = tkfont.Font(family=mono, size=-12)
        self.f_badge = tkfont.Font(family=sans, size=-10, weight="bold")
        self.estilo = ttk.Style(root)
        self.estilo.theme_use("clam")
        self.editor = None
        self.construir()
        root.bind("<F5>", lambda e: self.ejecutar())

    def centrar(self):
        r = self.root
        r.update_idletasks()
        x = (r.winfo_screenwidth() - 1320) // 2
        y = (r.winfo_screenheight() - 820) // 2
        r.geometry("1320x820+%d+%d" % (max(x, 0), max(y, 0)))

    def aplicarTema(self):
        self.c = OSCURO if self.oscuro else CLARO
        c = self.c
        e = self.estilo
        e.layout("Symb.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {
            "children": [("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})], "sticky": "ns"})])
        e.configure("Symb.Vertical.TScrollbar", troughcolor=c["bgPanel"], background=mezcla(ACC, c["bgPanel"], 140),
                    bordercolor=c["bgPanel"], lightcolor=mezcla(ACC, c["bgPanel"], 140),
                    darkcolor=mezcla(ACC, c["bgPanel"], 140), width=10)
        e.map("Symb.Vertical.TScrollbar", background=[("active", ACC)])

    def barra(self, master, cmd):
        return ttk.Scrollbar(master, orient="vertical", command=cmd, style="Symb.Vertical.TScrollbar")

    def construir(self):
        self.aplicarTema()
        c = self.c
        self.raiz = tk.Frame(self.root, bg=c["bgBase"])
        self.raiz.pack(fill="both", expand=True)
        self.header()
        self.footer()
        self.cuerpo()

    def _colorTerminal(self, tipo):
        if tipo == "ok":
            return OK
        if tipo == "err":
            return self.c["errFg"]
        return self.c["textMut"]

    def reconstruir(self):
        actual = self.editor.get("1.0", "end-1c") if self.editor is not None else ""
        guia_abierta = self.winGuia is not None and self.winGuia.winfo_exists()
        if guia_abierta:
            self.winGuia.destroy()
            self.winGuia = None
        self.raiz.destroy()
        self.construir()
        self.editor.insert("1.0", actual)
        self.actualizarLineas()
        self.cuads.poner(self._ultimas_cuads)
        self.ponerErrores(self._ultimo_err_txt, self._ultimo_err_tipo)
        if guia_abierta:
            self.mostrarGuia()

    def header(self):
        c = self.c
        h = tk.Frame(self.raiz, bg=c["bgHeader"], height=68)
        h.pack(side="top", fill="x")
        h.pack_propagate(False)
        tk.Frame(self.raiz, bg=ACC, height=2).pack(side="top", fill="x")

        marca = tk.Frame(h, bg=c["bgHeader"])
        marca.pack(side="left", padx=(22, 0), fill="y")
        tk.Frame(marca, bg=c["bgHeader"]).pack(expand=True)
        tk.Label(marca, text="SYMBIOTE", font=self.f_title, fg=ACC, bg=c["bgHeader"], anchor="w").pack(anchor="w")
        tk.Label(marca, text="COMPILADOR — CUADRUPLOS Y TRADUCTOR C++", font=self.f_sub, fg=c["textMut"],
                 bg=c["bgHeader"], anchor="w").pack(anchor="w")
        tk.Frame(marca, bg=c["bgHeader"]).pack(expand=True)

        acc = tk.Frame(h, bg=c["bgHeader"])
        acc.pack(side="right", padx=(0, 18), fill="y")
        fila = tk.Frame(acc, bg=c["bgHeader"])
        fila.pack(expand=True)

        def b(txt, cmd, dest=False):
            bg = ACC if dest else c["bgCard"]
            fg = "#ffffff" if dest else c["textPri"]
            bd = ACC if dest else c["borde"]
            w = Boton(fila, txt, cmd, self.f_uib, bg, fg, bd, c["bgHeader"])
            w.pack(side="left", padx=4)
            return w

        b("Guia", self.mostrarGuia)
        b("Ejemplo", self.cargarEjemplo)
        b("Abrir", self.abrirArchivo)
        b("Guardar", self.guardarArchivo)
        b("☀" if self.oscuro else "☾", self.alternarTema)
        tk.Frame(fila, bg=c["bgHeader"], width=10).pack(side="left")
        b("Analizar  F5", self.ejecutar, True)

    def footer(self):
        c = self.c
        tk.Frame(self.raiz, bg=c["divider"], height=1).pack(side="bottom", fill="x")
        f = tk.Frame(self.raiz, bg=c["bgHeader"], height=33)
        f.pack(side="bottom", fill="x")
        f.pack_propagate(False)
        self.lblEstado = tk.Label(f, text="  Listo", font=self.f_ui, fg=c["textMut"], bg=c["bgHeader"])
        self.lblEstado.pack(side="left")
        self.lblConteo = tk.Label(f, text="0 tokens  ", font=self.f_ui, fg=c["textMut"], bg=c["bgHeader"])
        self.lblConteo.pack(side="right")

    def cuerpo(self):
        c = self.c
        cu = tk.Frame(self.raiz, bg=c["bgBase"])
        cu.pack(side="top", fill="both", expand=True, padx=14, pady=(14, 8))

        self.pw_v = tk.PanedWindow(cu, orient="vertical", sashwidth=8, bg=c["bgBase"], bd=0, sashrelief="flat")
        self.pw_v.pack(fill="both", expand=True)

        self.pw_h = tk.PanedWindow(self.pw_v, orient="horizontal", sashwidth=8, bg=c["bgBase"], bd=0, sashrelief="flat")
        izq = self.panelEditor(self.pw_h)
        der = self.panelCuadruplos(self.pw_h)
        self.pw_h.add(izq, stretch="always", minsize=320)
        self.pw_h.add(der, stretch="always", minsize=320)

        term = self.panelTerminal(self.pw_v)

        self.pw_v.add(self.pw_h, stretch="always", minsize=260)
        self.pw_v.add(term, stretch="never", minsize=120)

        self.root.after(40, self._ajustarPaneles)

    def _ajustarPaneles(self):
        try:
            self.root.update_idletasks()
            alto = self.pw_v.winfo_height()
            ancho = self.pw_h.winfo_width()
            if alto > 300:
                self.pw_v.sash_place(0, 0, int(alto * 0.72))
            if ancho > 500:
                self.pw_h.sash_place(0, int(ancho * 0.50), 0)
        except tk.TclError:
            pass

    def tarjeta(self, master, titulo):
        c = self.c
        p = tk.Frame(master, bg=c["bgCard"], highlightbackground=c["borde"], highlightcolor=c["borde"],
                     highlightthickness=1)
        tk.Label(p, text=titulo.upper(), font=self.f_sub, fg=ACC2, bg=c["bgCard"], anchor="w").pack(
            side="top", fill="x", padx=14, pady=(10, 6))
        inner = tk.Frame(p, bg=c["bgCard"])
        inner.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        return p, inner

    def panelEditor(self, master):
        c = self.c
        p, inner = self.tarjeta(master, "Codigo fuente")
        marco = tk.Frame(inner, bg=c["bgEditor"], highlightbackground=c["divider"], highlightthickness=1)
        marco.pack(fill="both", expand=True)
        self.sbEd = self.barra(marco, self.scrollJunto)
        self.sbEd.pack(side="right", fill="y")
        self.lineNums = tk.Text(marco, width=4, font=self.f_code, bg=c["bgEditor"], fg=c["textMut"], bd=0,
                                highlightthickness=0, padx=8, pady=8, takefocus=0, cursor="arrow", wrap="none",
                                state="disabled", spacing1=0)
        self.lineNums.tag_configure("r", justify="right")
        self.lineNums.pack(side="left", fill="y")
        self.editor = tk.Text(marco, font=self.f_code, bg=c["bgEditor"], fg=c["textCode"], bd=0,
                              highlightthickness=0, insertbackground=ACC, padx=8, pady=8, undo=True,
                              wrap="none", selectbackground=c["selBg"], tabs=(self.f_code.measure("    "),))
        self.editor.pack(side="left", fill="both", expand=True)
        self.editor.configure(yscrollcommand=self.yJunto)
        self.editor.bind("<<Modified>>", self.modificado)
        self.editor.bind("<Tab>", lambda e: (self.editor.insert("insert", "\t"), "break")[1])
        self.lineNums.bind("<MouseWheel>", lambda e: "break")
        self.lineNums.bind("<Button-1>", lambda e: "break")
        self.actualizarLineas()
        return p

    def scrollJunto(self, *a):
        self.editor.yview(*a)
        self.lineNums.yview(*a)

    def yJunto(self, a, b):
        self.sbEd.set(a, b)
        self.lineNums.yview_moveto(a)

    def modificado(self, e=None):
        if self.editor.edit_modified():
            self.actualizarLineas()
            self.editor.edit_modified(False)

    def actualizarLineas(self):
        n = int(self.editor.index("end-1c").split(".")[0])
        n = max(n, 1)
        txt = "\n".join(str(i) for i in range(1, n + 1)) + "\n"
        ln = self.lineNums
        ln.configure(state="normal")
        ln.delete("1.0", "end")
        ln.insert("1.0", txt, "r")
        ln.configure(state="disabled")
        ln.yview_moveto(self.editor.yview()[0])

    def panelCuadruplos(self, master):
        c = self.c
        p, inner = self.tarjeta(master, "Cuadruplos")
        marco = tk.Frame(inner, bg=c["bgCard"], highlightbackground=c["divider"], highlightthickness=1)
        marco.pack(fill="both", expand=True)
        self.cuads = TablaCuad(marco, self)
        self.cuads.pack(fill="both", expand=True)
        return p

    def panelTerminal(self, master):
        c = self.c
        p, inner = self.tarjeta(master, "Terminal — Errores")
        self.errores = self.areaTexto(inner, c["textMut"], (8, 10), bg=c["bgEditor"])
        self.errores[0].pack(fill="both", expand=True)
        self.ponerErrores(self._ultimo_err_txt, self._ultimo_err_tipo)
        return p

    def areaTexto(self, master, fg, pad, bg=None):
        c = self.c
        fondo = bg if bg is not None else c["bgCard"]
        m = tk.Frame(master, bg=fondo, highlightbackground=c["divider"], highlightthickness=1)
        sb = self.barra(m, None)
        sb.pack(side="right", fill="y")
        t = tk.Text(m, font=self.f_tabla, bg=fondo, fg=fg, bd=0, highlightthickness=0,
                    padx=pad[1], pady=pad[0], wrap="none", state="disabled", cursor="arrow",
                    selectbackground=c["selBg"], yscrollcommand=sb.set)
        sb.configure(command=t.yview)
        t.pack(side="left", fill="both", expand=True)
        return m, t

    def mostrarGuia(self):
        if self.winGuia is not None and self.winGuia.winfo_exists():
            self.winGuia.deiconify()
            self.winGuia.lift()
            self.winGuia.focus_force()
            return

        c = self.c
        w = tk.Toplevel(self.root)
        w.title("Symbiote — Guia rapida")
        w.configure(bg=c["bgBase"])
        w.geometry("640x620")
        w.minsize(500, 420)
        w.transient(self.root)

        self.root.update_idletasks()
        gx = self.root.winfo_x() + (self.root.winfo_width() - 640) // 2
        gy = self.root.winfo_y() + (self.root.winfo_height() - 620) // 2
        w.geometry("640x620+%d+%d" % (max(gx, 0), max(gy, 0)))

        top = tk.Frame(w, bg=c["bgHeader"], height=52)
        top.pack(side="top", fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="SYMBIOTE — GUIA RAPIDA", font=self.f_uib, fg=ACC, bg=c["bgHeader"]).pack(
            side="left", padx=18, pady=14)
        tk.Frame(w, bg=ACC, height=2).pack(side="top", fill="x")

        cont = tk.Frame(w, bg=c["bgBase"])
        cont.pack(fill="both", expand=True, padx=14, pady=12)
        marco, txt = self.areaTexto(cont, c["textPri"], (12, 14), bg=c["bgEditor"])
        marco.pack(fill="both", expand=True)
        txt.configure(state="normal", wrap="word")
        txt.insert("1.0", GUIA)
        txt.configure(state="disabled")

        pie = tk.Frame(w, bg=c["bgBase"])
        pie.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
        btn = Boton(pie, "Cerrar", w.destroy, self.f_uib, ACC, "#ffffff", ACC, c["bgBase"])
        btn.pack(side="right")

        self.winGuia = w

    def setEstado(self, msg, ok):
        self.lblEstado.configure(text="  " + msg, fg=OK if ok else BAD)

    def alternarTema(self):
        self.oscuro = not self.oscuro
        self.reconstruir()

    def ponerErrores(self, txt, tipo="err"):
        self._ultimo_err_txt = txt
        self._ultimo_err_tipo = tipo
        t = self.errores[1]
        t.configure(state="normal", fg=self._colorTerminal(tipo))
        t.delete("1.0", "end")
        t.insert("1.0", txt)
        t.configure(state="disabled")

    def ejecutar(self):
        codigo = self.editor.get("1.0", "end-1c")
        lex = Lexer(codigo)
        toks = lex.analizar()

        errsLex = lex.getErrores()
        self.lblConteo.configure(text="%d tokens  " % (len(toks) - 1))

        p = Parser(toks)
        p.parse()
        errsSin = p.getErrores()

        s = Semantico()
        s.analizar(p.getAst())
        errsSem = s.getErrores()

        todos = []
        todos += ["nope 601: " + e for e in errsLex]
        todos += ["nope 602: " + e for e in errsSin]
        todos += ["nope 603: " + e for e in errsSem]

        total = len(todos)
        if total == 0:
            try:
                filas = Cuadruples.generar(codigo)
                self._ultimas_cuads = filas
                self.cuads.poner(filas)
                self.codigo_cpp = traducir(Cuadruples.cuadruplos)
                self.ponerErrores("Sin errores. Cuadruplos y traduccion a C++ listos.", "ok")
                self.setEstado("Analisis completo sin errores", True)
                return True
            except Exception as ex:
                self._ultimas_cuads = []
                self.cuads.poner([])
                self.codigo_cpp = None
                self.ponerErrores("Error al generar cuadruplos o traducir a C++: " + str(ex), "err")
                self.setEstado("Error al generar cuadruplos / C++", False)
                return False
        else:
            self._ultimas_cuads = []
            self.cuads.poner([])
            self.codigo_cpp = None
            self.ponerErrores("\n".join(todos), "err")
            self.setEstado("%d error(es) encontrado(s) — revisa la terminal inferior" % total, False)
            return False

    def cargarEjemplo(self):
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", EJEMPLO)
        self.actualizarLineas()
        self.setEstado("Ejemplo cargado", True)

    def abrirArchivo(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("Symbiote (*.sym;*.txt)", "*.sym *.txt"), ("Todos (*.*)", "*.*")]
        )
        if not ruta:
            return
        try:
            with open(ruta, encoding="utf-8") as f:
                cont = f.read()
            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", cont)
            self.actualizarLineas()
            self.setEstado("Archivo abierto: " + os.path.basename(ruta), True)
        except OSError:
            self.setEstado("No se pudo abrir el archivo", False)

    def guardarArchivo(self):
        ruta = filedialog.asksaveasfilename(filetypes=[("Symbiote (*.sym)", "*.sym")])
        if not ruta:
            return
        if not ruta.lower().endswith(".sym"):
            ruta += ".sym"
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
        except OSError:
            self.setEstado("No se pudo guardar el archivo", False)
            return

        ok = self.ejecutar()
        if ok and self.codigo_cpp is not None:
            ruta_cpp = os.path.splitext(ruta)[0] + ".cpp"
            try:
                with open(ruta_cpp, "w", encoding="utf-8") as f:
                    f.write(self.codigo_cpp)
                self.ponerErrores(
                    "Sin errores.\nArchivo guardado: %s\nCodigo C++ generado: %s"
                    % (os.path.basename(ruta), os.path.basename(ruta_cpp)),
                    "ok",
                )
                self.setEstado(
                    "Guardado: %s y %s" % (os.path.basename(ruta), os.path.basename(ruta_cpp)),
                    True,
                )
            except OSError:
                self.setEstado("Se guardo .sym pero no se pudo guardar el .cpp", False)
        else:
            self.setEstado(
                "Guardado: %s (corrige los errores para generar el .cpp)" % os.path.basename(ruta),
                False,
            )
