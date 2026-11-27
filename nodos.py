class Nodo:
    def __init__(self):
        self.ln = 0
        self.col = 0


class Expr(Nodo):
    pass


class Param:
    def __init__(self):
        self.nombre = None
        self.tipo = None
        self.arr = False


class Programa(Nodo):
    def __init__(self):
        super().__init__()
        self.cuerpo = None


class FnDecl(Nodo):
    def __init__(self):
        super().__init__()
        self.nombre = None
        self.params = []
        self.retTipo = None
        self.cuerpo = None


class Bloque(Nodo):
    def __init__(self):
        super().__init__()
        self.sentencias = []


class LetDecl(Nodo):
    def __init__(self):
        super().__init__()
        self.nombre = None
        self.tipo = None
        self.arr = False
        self.valor = None
        self.valoresArr = None


class Asigna(Nodo):
    def __init__(self):
        super().__init__()
        self.nombre = None
        self.indice = None
        self.valor = None


class Llamada(Expr):
    def __init__(self):
        super().__init__()
        self.nombre = None
        self.args = []


class Si(Nodo):
    def __init__(self):
        super().__init__()
        self.cond = None
        self.entonces = None
        self.sino = None


class Mientras(Nodo):
    def __init__(self):
        super().__init__()
        self.cond = None
        self.cuerpo = None


class Para(Nodo):
    def __init__(self):
        super().__init__()
        self.variable = None
        self.inicio = None
        self.fin = None
        self.cuerpo = None


class Emitir(Nodo):
    def __init__(self):
        super().__init__()
        self.valor = None


class Retorno(Nodo):
    def __init__(self):
        super().__init__()
        self.valor = None


class Literal(Expr):
    def __init__(self):
        super().__init__()
        self.tipo = None
        self.valor = None


class Variable(Expr):
    def __init__(self):
        super().__init__()
        self.nombre = None
        self.indice = None


class Binaria(Expr):
    def __init__(self):
        super().__init__()
        self.op = None
        self.izq = None
        self.der = None


class Unaria(Expr):
    def __init__(self):
        super().__init__()
        self.op = None
        self.expr = None


class Cast(Expr):
    def __init__(self):
        super().__init__()
        self.expr = None
        self.destino = None


class Entrada(Nodo):
    def __init__(self):
        super().__init__()
        self.variable = None
        self.indice = None