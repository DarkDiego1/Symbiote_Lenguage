from tokens import T
from nodos import (FnDecl, LetDecl, Asigna, Llamada, Si, Entrada, Mientras, Para, Emitir, Retorno,
                   Bloque, Literal, Variable, Cast, Unaria, Binaria)


class VarInfo:
    def __init__(self, tipo, arr):
        self.tipo = tipo
        self.arr = arr


class FnInfo:
    def __init__(self, params, ret):
        self.params = params
        self.ret = ret


def nomTipo(t):
    if t is None:
        return "desconocido"
    return t.name.lower()


def esNumerico(t):
    return t is T.INT or t is T.FLOAT


def compat(decl, val):
    if decl is val:
        return True
    return decl is T.FLOAT and val is T.INT


SIMBOLOS = {
    T.MINUS: "-", T.STAR: "*", T.SLASH: "/", T.LT: "<", T.GT: ">",
    T.LE: "<=", T.GE: ">=", T.AND: "&&", T.OR: "||",
}


def simboloOp(op):
    return SIMBOLOS.get(op, op.name)


class Semantico:
    def __init__(self):
        self.errs = []
        self.vars = {}
        self.fns = {}

    def getErrores(self):
        return self.errs

    def e(self, n, msg):
        self.errs.append("Error semantico [L%d:C%d]: %s" % (n.ln, n.col, msg))

    def analizar(self, p):
        self.errs = []
        self.vars = {}
        self.fns = {}
        if p is None or p.cuerpo is None:
            return
        self.registrarFns(p.cuerpo)
        self.bloque(p.cuerpo)

    def registrarFns(self, b):
        for n in b.sentencias:
            if isinstance(n, FnDecl):
                self.fns[n.nombre] = FnInfo([pr.tipo for pr in n.params], n.retTipo)

    def bloque(self, b):
        if b is None:
            return
        for n in b.sentencias:
            self.sentencia(n)

    def sentencia(self, n):
        if isinstance(n, FnDecl):
            self.fnDecl(n)
        elif isinstance(n, LetDecl):
            self.let(n)
        elif isinstance(n, Asigna):
            self.asigna(n)
        elif isinstance(n, Llamada):
            self.tipoLlamada(n)
        elif isinstance(n, Si):
            self.si(n)
        elif isinstance(n, Entrada):
            self.entrada(n)
        elif isinstance(n, Mientras):
            self.mientras(n)
        elif isinstance(n, Para):
            self.para(n)
        elif isinstance(n, Emitir):
            self.emitir(n)
        elif isinstance(n, Retorno):
            self.retorno(n)
        elif isinstance(n, Bloque):
            self.bloque(n)

    def fnDecl(self, f):
        pts = [pr.tipo for pr in f.params]
        if f.nombre not in self.fns:
            self.fns[f.nombre] = FnInfo(pts, f.retTipo)

        vistos = []
        for pr in f.params:
            if pr.nombre in vistos:
                self.e(f, "el parametro '%s' esta repetido en la funcion '%s'" % (pr.nombre, f.nombre))
            vistos.append(pr.nombre)

        exterior = self.vars
        self.vars = dict(exterior)
        for pr in f.params:
            self.vars[pr.nombre] = VarInfo(pr.tipo, pr.arr)
        self.registrarFns(f.cuerpo)
        self.bloque(f.cuerpo)
        self.vars = exterior

    def let(self, n):
        if n.nombre is None:
            return
        if n.nombre in self.vars:
            self.e(n, "variable '%s' ya declarada" % n.nombre)
        else:
            self.vars[n.nombre] = VarInfo(n.tipo, n.arr)

        if n.arr and n.valoresArr is not None:
            for ex in n.valoresArr:
                tv = self.tipo(ex)
                if n.tipo is not None and tv is not None and not compat(n.tipo, tv):
                    self.e(n, "elemento de arreglo incompatible con " + nomTipo(n.tipo))
        elif n.valor is not None:
            tv = self.tipo(n.valor)
            if n.tipo is not None and tv is not None and not compat(n.tipo, tv):
                self.e(n, "tipo incompatible — '%s' es %s pero se asigna %s" % (n.nombre, nomTipo(n.tipo), nomTipo(tv)))

    def asigna(self, n):
        info = self.vars.get(n.nombre)
        if info is None:
            self.e(n, "variable '%s' no declarada" % n.nombre)

        if n.indice is not None:
            if info is not None and not info.arr:
                self.e(n, "'%s' no es un arreglo" % n.nombre)
            ti = self.tipo(n.indice)
            if ti is not None and ti is not T.INT:
                self.e(n, "el indice debe ser int")

        tv = self.tipo(n.valor)
        if info is not None and tv is not None and not compat(info.tipo, tv):
            self.e(n, "tipo incompatible — '%s' es %s pero se asigna %s" % (n.nombre, nomTipo(info.tipo), nomTipo(tv)))

    def si(self, n):
        tc = self.tipo(n.cond)
        if tc is not None and tc is not T.BOOL:
            self.e(n, "la condicion de 'if' debe ser bool")
        self.bloque(n.entonces)
        if isinstance(n.sino, Bloque):
            self.bloque(n.sino)
        elif isinstance(n.sino, Si):
            self.si(n.sino)

    def mientras(self, n):
        tc = self.tipo(n.cond)
        if tc is not None and tc is not T.BOOL:
            self.e(n, "la condicion de 'while' debe ser bool")
        self.bloque(n.cuerpo)

    def para(self, n):
        if n.variable is not None:
            if n.variable in self.vars:
                self.e(n, "variable '%s' ya declarada" % n.variable)
            else:
                self.vars[n.variable] = VarInfo(T.INT, False)
        ti = self.tipo(n.inicio)
        tf = self.tipo(n.fin)
        if ti is not None and ti is not T.INT:
            self.e(n, "el inicio de 'for' debe ser int")
        if tf is not None and tf is not T.INT:
            self.e(n, "el final de 'for' debe ser int")
        self.bloque(n.cuerpo)

    def emitir(self, n):
        self.tipo(n.valor)

    def retorno(self, n):
        if n.valor is not None:
            self.tipo(n.valor)

    def tipoLlamada(self, n):
        fi = self.fns.get(n.nombre)
        if fi is None:
            self.e(n, "funcion '%s' no declarada" % n.nombre)
        for i, a in enumerate(n.args):
            ta = self.tipo(a)
            if fi is not None and i < len(fi.params) and ta is not None and not compat(fi.params[i], ta):
                self.e(n, "argumento %d incompatible en la llamada a '%s'" % (i + 1, n.nombre))
        if fi is not None and len(n.args) != len(fi.params):
            self.e(n, "'%s' espera %d argumento(s), se dieron %d" % (n.nombre, len(fi.params), len(n.args)))
        return fi.ret if fi is not None else None

    def tipo(self, ex):
        if ex is None:
            return None

        if isinstance(ex, Literal):
            t = ex.tipo
            if t is T.LIT_INT:
                return T.INT
            if t is T.LIT_FLOAT:
                return T.FLOAT
            if t is T.LIT_STRING:
                return T.STRING
            if t is T.TRUE or t is T.FALSE:
                return T.BOOL
            return None

        if isinstance(ex, Variable):
            vi = self.vars.get(ex.nombre)
            if vi is None:
                self.e(ex, "variable '%s' no declarada" % ex.nombre)
                if ex.indice is not None:
                    self.tipo(ex.indice)
                return None
            if ex.indice is not None:
                if not vi.arr:
                    self.e(ex, "'%s' no es un arreglo" % ex.nombre)
                ti = self.tipo(ex.indice)
                if ti is not None and ti is not T.INT:
                    self.e(ex, "el indice debe ser int")
            return vi.tipo

        if isinstance(ex, Llamada):
            return self.tipoLlamada(ex)

        if isinstance(ex, Cast):
            self.tipo(ex.expr)
            if ex.destino not in (T.INT, T.FLOAT, T.STRING, T.BOOL):
                self.e(ex, "tipo de destino invalido para cast '%s'" % nomTipo(ex.destino))
                return None
            return ex.destino

        if isinstance(ex, Unaria):
            t = self.tipo(ex.expr)
            if ex.op is T.NOT:
                if t is not None and t is not T.BOOL:
                    self.e(ex, "el operador '!' requiere bool, se uso " + nomTipo(t))
                return T.BOOL
            if t is not None and t is not T.INT and t is not T.FLOAT:
                self.e(ex, "el operador unario '-' no es valido para " + nomTipo(t))
                return None
            return t

        if isinstance(ex, Binaria):
            izq = self.tipo(ex.izq)
            der = self.tipo(ex.der)
            sabemos = izq is not None and der is not None
            op = ex.op
            if op is T.PLUS:
                if not sabemos:
                    return None
                if izq is T.INT and der is T.INT:
                    return T.INT
                if esNumerico(izq) and esNumerico(der):
                    return T.FLOAT
                if izq is T.STRING and der is T.STRING:
                    return T.STRING
                self.e(ex, "operacion '+' invalida entre %s y %s" % (nomTipo(izq), nomTipo(der)))
                return None
            if op in (T.MINUS, T.STAR, T.SLASH):
                if not sabemos:
                    return None
                if izq is T.INT and der is T.INT:
                    return T.INT
                if esNumerico(izq) and esNumerico(der):
                    return T.FLOAT
                self.e(ex, "operacion '%s' invalida entre %s y %s" % (simboloOp(op), nomTipo(izq), nomTipo(der)))
                return None
            if op in (T.EQ, T.NEQ):
                if sabemos and not ((esNumerico(izq) and esNumerico(der)) or izq is der):
                    self.e(ex, "no se puede comparar %s con %s" % (nomTipo(izq), nomTipo(der)))
                return T.BOOL
            if op in (T.LT, T.GT, T.LE, T.GE):
                if sabemos and not (esNumerico(izq) and esNumerico(der)):
                    self.e(ex, "la comparacion '%s' requiere valores numericos, se uso %s y %s" % (simboloOp(op), nomTipo(izq), nomTipo(der)))
                return T.BOOL
            if op in (T.AND, T.OR):
                if sabemos and not (izq is T.BOOL and der is T.BOOL):
                    self.e(ex, "el operador '%s' requiere bool, se uso %s y %s" % (simboloOp(op), nomTipo(izq), nomTipo(der)))
                return T.BOOL
            return None

        return None

    def entrada(self, n):
        if n.variable is None:
            return
        info = self.vars.get(n.variable)
        if info is None:
            self.e(n, "variable '%s' no declarada en 'in'" % n.variable)
            return
        if n.indice is not None:
            if not info.arr:
                self.e(n, "'%s' no es un arreglo" % n.variable)
            ti = self.tipo(n.indice)
            if ti is not None and ti is not T.INT:
                self.e(n, "el indice debe ser int")