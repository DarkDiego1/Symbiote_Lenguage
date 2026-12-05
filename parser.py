from tokens import T, TIPOS
from nodos import (Programa, FnDecl, Param, Bloque, LetDecl, Asigna, Llamada, Si, Mientras,
                   Para, Emitir, Retorno, Literal, Variable, Binaria, Unaria, Cast, Entrada)


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.pos = 0
        self.errs = []
        self.ast = None

    def getErrores(self):
        return self.errs

    def getAst(self):
        return self.ast

    def peek(self):
        return self.toks[self.pos] if self.pos < len(self.toks) else self.toks[-1]

    def peek2(self):
        return self.toks[self.pos + 1] if self.pos + 1 < len(self.toks) else self.toks[-1]

    def advance(self):
        t = self.peek()
        if t.tipo is not T.EOF:
            self.pos += 1
        return t

    def check(self, t):
        return self.peek().tipo is t

    def match(self, t):
        if self.check(t):
            self.advance()
            return True
        return False

    def err(self, tk, msg):
        self.errs.append("Error sintactico [L%d:C%d]: %s" % (tk.ln, tk.col, msg))

    def expect(self, t, msg):
        if not self.match(t):
            tk = self.peek()
            self.err(tk, msg + " — se encontro '" + tk.lex + "'")

    def isTipo(self):
        return self.peek().tipo in TIPOS

    def parse(self):
        self.ast = Programa()
        self.expect(T.ENTRY, "el programa debe iniciar con 'ITS DANGEROUS TO GO ALONE, TAKE THIS'")
        self.ast.cuerpo = self.parseBloque()
        if not self.check(T.EOF):
            self.err(self.peek(), "codigo inesperado al final del programa")

    def parseTipo(self):
        if not self.isTipo():
            t = self.peek()
            self.err(t, "se esperaba un tipo, se encontro '" + t.lex + "'")
            return None
        return self.advance().tipo

    def parseFn(self):
        f = self.advance()
        n = FnDecl()
        n.ln = f.ln
        n.col = f.col
        if not self.check(T.IDENT):
            self.err(self.peek(), "se esperaba nombre de funcion")
            self.sincronizar()
            return n
        n.nombre = self.advance().lex
        self.expect(T.LPAREN, "se esperaba '(' despues del nombre de la funcion")
        if not self.check(T.RPAREN):
            while True:
                pr = Param()
                if not self.check(T.IDENT):
                    self.err(self.peek(), "se esperaba nombre de parametro")
                    break
                pr.nombre = self.advance().lex
                self.expect(T.BE, "se esperaba 'be' despues del parametro '" + pr.nombre + "'")
                pr.tipo = self.parseTipo()
                if self.match(T.LBRACKET):
                    self.expect(T.RBRACKET, "se esperaba ']'")
                    pr.arr = True
                n.params.append(pr)
                if not self.match(T.COMMA):
                    break
        self.expect(T.RPAREN, "se esperaba ')' para cerrar los parametros")
        self.expect(T.ARROW, "se esperaba '->' seguido del tipo de retorno")
        n.retTipo = self.parseTipo()
        n.cuerpo = self.parseBloque()
        return n

    def parseBloque(self):
        ab = self.peek()
        b = Bloque()
        b.ln = ab.ln
        b.col = ab.col
        self.expect(T.LBRACE, "se esperaba '{' para abrir el bloque")
        while not self.check(T.RBRACE) and not self.check(T.EOF):
            b.sentencias.append(self.parseSentencia())
        self.expect(T.RBRACE, "se esperaba '}' para cerrar el bloque")
        return b

    def parseSentencia(self):
        if self.check(T.ERROR):
            self.advance()
            return Bloque()
        if self.check(T.LET):
            return self.parseLet()
        if self.check(T.MAKE):
            return self.parseFn()
        if self.check(T.IDENT) and self.peek2().tipo in (T.ASSIGN, T.LBRACKET):
            return self.parseAsigna()
        if self.check(T.IDENT) and self.peek2().tipo is T.LPAREN:
            ll = self.parseLlamada()
            self.expect(T.SEMI, "se esperaba ';'")
            return ll
        if self.check(T.IF):
            return self.parseIf()
        if self.check(T.WHILE):
            return self.parseWhile()
        if self.check(T.FOR):
            return self.parseFor()
        if self.check(T.IN):
            return self.parseIn()
        if self.check(T.EMIT):
            return self.parseEmit()
        if self.check(T.RETURN):
            return self.parseReturn()
        if self.check(T.LBRACE):
            return self.parseBloque()
        t = self.peek()
        self.err(t, "sentencia desconocida '" + t.lex + "'")
        self.advance()
        return Bloque()

    def parseLet(self):
        kw = self.advance()
        n = LetDecl()
        n.ln = kw.ln
        n.col = kw.col
        if not self.check(T.IDENT):
            self.err(self.peek(), "se esperaba nombre de variable despues de 'let'")
            self.sincronizar()
            return n
        nom = self.advance()
        n.nombre = nom.lex
        n.ln = nom.ln
        n.col = nom.col
        self.expect(T.BE, "se esperaba 'be' despues de '" + n.nombre + "'")
        n.tipo = self.parseTipo()
        if self.match(T.LBRACKET):
            self.expect(T.RBRACKET, "se esperaba ']'")
            n.arr = True

        if self.match(T.ASSIGN):
            if n.arr:
                n.valoresArr = []
                self.expect(T.LBRACKET, "se esperaba '[' para inicializar el arreglo")
                while not self.check(T.RBRACKET) and not self.check(T.EOF):
                    n.valoresArr.append(self.expr())
                    if not self.check(T.RBRACKET):
                        self.expect(T.COMMA, "se esperaba ',' entre elementos del arreglo")
                self.expect(T.RBRACKET, "se esperaba ']' para cerrar el arreglo")
            else:
                n.valor = self.expr()
        self.expect(T.SEMI, "se esperaba ';' al final de la declaracion de '" + n.nombre + "'")
        return n

    def parseAsigna(self):
        nom = self.advance()
        n = Asigna()
        n.nombre = nom.lex
        n.ln = nom.ln
        n.col = nom.col
        if self.match(T.LBRACKET):
            n.indice = self.expr()
            self.expect(T.RBRACKET, "se esperaba ']'")
        self.expect(T.ASSIGN, "se esperaba '=' en la asignacion de '" + n.nombre + "'")
        n.valor = self.expr()
        self.expect(T.SEMI, "se esperaba ';' al final de la asignacion de '" + n.nombre + "'")
        return n

    def parseLlamada(self):
        nom = self.advance()
        n = Llamada()
        n.nombre = nom.lex
        n.ln = nom.ln
        n.col = nom.col
        self.advance()
        if not self.check(T.RPAREN):
            while True:
                n.args.append(self.expr())
                if not self.match(T.COMMA):
                    break
        self.expect(T.RPAREN, "se esperaba ')' para cerrar la llamada a '" + n.nombre + "'")
        return n

    def parseIf(self):
        kw = self.advance()
        n = Si()
        n.ln = kw.ln
        n.col = kw.col
        self.expect(T.LPAREN, "se esperaba '(' despues de 'if'")
        n.cond = self.expr()
        self.expect(T.RPAREN, "se esperaba ')' para cerrar la condicion")
        n.entonces = self.parseBloque()
        if self.match(T.ELSE):
            n.sino = self.parseIf() if self.check(T.IF) else self.parseBloque()
        return n

    def parseWhile(self):
        kw = self.advance()
        n = Mientras()
        n.ln = kw.ln
        n.col = kw.col
        n.cond = self.expr()
        n.cuerpo = self.parseBloque()
        return n

    def parseFor(self):
        kw = self.advance()
        n = Para()
        n.ln = kw.ln
        n.col = kw.col
        if not self.check(T.IDENT):
            self.err(self.peek(), "se esperaba el nombre del contador despues de 'for'")
            self.sincronizar()
            return n
        n.variable = self.advance().lex
        self.expect(T.IN, "se esperaba 'in' despues del contador de 'for'")
        n.inicio = self.expr()
        self.expect(T.TO, "se esperaba 'to' entre los dos extremos de 'for'")
        n.fin = self.expr()
        n.cuerpo = self.parseBloque()
        return n

    def parseEmit(self):
        kw = self.advance()
        n = Emitir()
        n.ln = kw.ln
        n.col = kw.col
        self.expect(T.LPAREN, "se esperaba '(' despues de 'emit'")
        n.valor = self.expr()
        self.expect(T.RPAREN, "se esperaba ')' para cerrar 'emit'")
        self.expect(T.SEMI, "se esperaba ';' despues de 'emit'")
        return n

    def parseIn(self):
        kw = self.advance()
        n = Entrada()
        n.ln = kw.ln
        n.col = kw.col
        self.expect(T.LPAREN, "se esperaba '(' despues de 'in'")
        if not self.check(T.IDENT):
            self.err(self.peek(), "se esperaba nombre de variable en 'in'")
            self.sincronizar()
            return n
        n.variable = self.advance().lex
        if self.match(T.LBRACKET):
            n.indice = self.expr()
            self.expect(T.RBRACKET, "se esperaba ']'")
        self.expect(T.RPAREN, "se esperaba ')' para cerrar 'in'")
        self.expect(T.SEMI, "se esperaba ';' despues de 'in'")
        return n

    def parseReturn(self):
        kw = self.advance()
        n = Retorno()
        n.ln = kw.ln
        n.col = kw.col
        if not self.check(T.SEMI):
            n.valor = self.expr()
        self.expect(T.SEMI, "se esperaba ';' despues de 'return'")
        return n

    def expr(self):
        return self.orExpr()

    def nivel(self, sub, ops):
        t = sub()
        while self.peek().tipo in ops:
            op = self.advance()
            d = sub()
            t = self.bin(op, t, d)
        return t

    def orExpr(self):
        return self.nivel(self.andExpr, (T.OR,))

    def andExpr(self):
        return self.nivel(self.eqExpr, (T.AND,))

    def eqExpr(self):
        return self.nivel(self.cmpExpr, (T.EQ, T.NEQ))

    def cmpExpr(self):
        return self.nivel(self.addExpr, (T.LT, T.GT, T.LE, T.GE))

    def addExpr(self):
        return self.nivel(self.mulExpr, (T.PLUS, T.MINUS))

    def mulExpr(self):
        return self.nivel(self.unaryExpr, (T.STAR, T.SLASH))

    def bin(self, op, izq, der):
        b = Binaria()
        b.op = op.tipo
        b.izq = izq
        b.der = der
        b.ln = op.ln
        b.col = op.col
        return b

    def unaryExpr(self):
        if self.check(T.NOT) or self.check(T.MINUS):
            op = self.advance()
            u = Unaria()
            u.op = op.tipo
            u.expr = self.unaryExpr()
            u.ln = op.ln
            u.col = op.col
            return u
        return self.castExpr()

    def castExpr(self):
        e = self.primario()
        while self.check(T.AS):
            kw = self.advance()
            destino = self.parseTipo()
            c = Cast()
            c.expr = e
            c.destino = destino
            c.ln = kw.ln
            c.col = kw.col
            e = c
        return e

    def primario(self):
        if self.peek().tipo in (T.LIT_INT, T.LIT_FLOAT, T.LIT_STRING, T.TRUE, T.FALSE):
            t = self.advance()
            l = Literal()
            l.tipo = t.tipo
            l.valor = t.lex
            l.ln = t.ln
            l.col = t.col
            return l

        if self.check(T.IDENT) and self.peek2().tipo is T.LPAREN:
            return self.parseLlamada()

        if self.check(T.IDENT):
            t = self.advance()
            v = Variable()
            v.nombre = t.lex
            v.ln = t.ln
            v.col = t.col
            if self.match(T.LBRACKET):
                v.indice = self.expr()
                self.expect(T.RBRACKET, "se esperaba ']'")
            return v

        if self.match(T.LPAREN):
            t = self.expr()
            self.expect(T.RPAREN, "se esperaba ')' para cerrar la expresion")
            return t

        t = self.peek()
        if t.tipo not in (T.EOF, T.SEMI, T.RBRACE, T.RPAREN, T.RBRACKET, T.COMMA):
            self.err(t, "expresion invalida '" + t.lex + "'")
            self.advance()
        dummy = Literal()
        dummy.ln = t.ln
        dummy.col = t.col
        return dummy

    def sincronizar(self):
        while not self.check(T.SEMI) and not self.check(T.RBRACE) and not self.check(T.EOF):
            self.advance()
        if self.check(T.SEMI):
            self.advance()