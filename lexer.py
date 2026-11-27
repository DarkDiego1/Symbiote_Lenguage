from tokens import T, Token

KW = {
    "let": T.LET, "be": T.BE, "as": T.AS, "if": T.IF, "else": T.ELSE,
    "while": T.WHILE, "for": T.FOR, "in": T.IN, "to": T.TO, "make": T.MAKE,
    "return": T.RETURN, "emit": T.EMIT, "int": T.INT, "float": T.FLOAT,
    "string": T.STRING, "bool": T.BOOL, "true": T.TRUE, "false": T.FALSE,
}

ENTRY_KW = "ITS DANGEROUS TO GO ALONE, TAKE THIS"

DOBLES = {
    "->": T.ARROW, "==": T.EQ, "!=": T.NEQ, "<=": T.LE,
    ">=": T.GE, "&&": T.AND, "||": T.OR,
}

SIMPLES = {
    "+": T.PLUS, "-": T.MINUS, "*": T.STAR, "/": T.SLASH, "=": T.ASSIGN,
    "<": T.LT, ">": T.GT, "!": T.NOT, "{": T.LBRACE, "}": T.RBRACE,
    "(": T.LPAREN, ")": T.RPAREN, "[": T.LBRACKET, "]": T.RBRACKET,
    ";": T.SEMI, ",": T.COMMA,
}


def es_dig(c):
    return c.isdecimal()


def es_let(c):
    return c.isalpha()


def es_letdig(c):
    return c.isalpha() or c.isdecimal()


class Lexer:
    def __init__(self, src):
        self.src = src
        self.pos = 0
        self.ln = 1
        self.col = 1
        self.toks = []
        self.errs = []

    def getErrores(self):
        return self.errs

    def analizar(self):
        self.toks = []
        self.errs = []
        self.pos = 0
        self.ln = 1
        self.col = 1
        src = self.src

        while self.pos < len(src):
            self.saltar()
            if self.pos >= len(src):
                break

            c = src[self.pos]
            if c == "\n":
                self.ln += 1
                self.col = 1
                self.pos += 1
                continue

            if self.intentarEntry():
                continue
            if es_dig(c):
                self.numero()
                continue
            if c == '"':
                self.cadena()
                continue
            if es_let(c) or c == "_":
                self.palabra()
                continue
            if self.simbolo(c):
                continue

            self.errs.append("Error lexico [L%d:C%d]: caracter desconocido '%s'" % (self.ln, self.col, c))
            self.toks.append(Token(T.ERROR, c, self.ln, self.col))
            self.pos += 1
            self.col += 1

        self.toks.append(Token(T.EOF, "", self.ln, self.col))
        return self.toks

    def saltar(self):
        src = self.src
        while self.pos < len(src):
            c = src[self.pos]
            if c == " ":
                self.col += 1
                self.pos += 1
            elif c == "\t":
                self.col += 4
                self.pos += 1
            elif c == "\r":
                self.pos += 1
            elif c == "\n":
                break
            elif c == "/" and self.pos + 1 < len(src) and src[self.pos + 1] == "/":
                while self.pos < len(src) and src[self.pos] != "\n":
                    self.pos += 1
                    self.col += 1
            else:
                break

    def intentarEntry(self):
        if self.src.startswith(ENTRY_KW, self.pos):
            self.toks.append(Token(T.ENTRY, ENTRY_KW, self.ln, self.col))
            self.pos += len(ENTRY_KW)
            self.col += len(ENTRY_KW)
            return True
        return False

    def numero(self):
        src = self.src
        ip = self.pos
        ic = self.col
        dec = False
        while self.pos < len(src) and es_dig(src[self.pos]):
            self.pos += 1
            self.col += 1
        if self.pos < len(src) and src[self.pos] == ".":
            self.pos += 1
            self.col += 1
            if self.pos < len(src) and es_dig(src[self.pos]):
                dec = True
                while self.pos < len(src) and es_dig(src[self.pos]):
                    self.pos += 1
                    self.col += 1
            else:
                lex = src[ip:self.pos]
                self.errs.append("Error lexico [L%d:C%d]: decimal mal formado '%s'" % (self.ln, ic, lex))
                self.toks.append(Token(T.ERROR, lex, self.ln, ic))
                return
        if self.pos < len(src) and (es_let(src[self.pos]) or src[self.pos] == "_"):
            while self.pos < len(src) and (es_letdig(src[self.pos]) or src[self.pos] == "_"):
                self.pos += 1
                self.col += 1
            t = src[ip:self.pos]
            self.errs.append("Error lexico [L%d:C%d]: numero pegado a letras '%s'" % (self.ln, ic, t))
            self.toks.append(Token(T.ERROR, t, self.ln, ic))
            return
        self.toks.append(Token(T.LIT_FLOAT if dec else T.LIT_INT, src[ip:self.pos], self.ln, ic))

    def cadena(self):
        src = self.src
        ic = self.col
        self.pos += 1
        self.col += 1
        ip = self.pos
        cerrada = False
        while self.pos < len(src) and src[self.pos] != "\n":
            if src[self.pos] == '"':
                cerrada = True
                break
            if src[self.pos] == "\\":
                self.pos += 1
                self.col += 1
            if self.pos < len(src):
                self.pos += 1
                self.col += 1
        cont = src[ip:self.pos]
        if cerrada:
            self.pos += 1
            self.col += 1
            self.toks.append(Token(T.LIT_STRING, '"' + cont + '"', self.ln, ic))
        else:
            self.errs.append("Error lexico [L%d:C%d]: cadena sin cerrar" % (self.ln, ic))
            self.toks.append(Token(T.ERROR, '"' + cont, self.ln, ic))

    def palabra(self):
        src = self.src
        ip = self.pos
        ic = self.col
        while self.pos < len(src) and (es_letdig(src[self.pos]) or src[self.pos] == "_"):
            self.pos += 1
            self.col += 1
        lex = src[ip:self.pos]
        if len(lex) > 64:
            self.errs.append("Error lexico [L%d:C%d]: identificador muy largo" % (self.ln, ic))
            self.toks.append(Token(T.ERROR, lex, self.ln, ic))
            return
        self.toks.append(Token(KW.get(lex, T.IDENT), lex, self.ln, ic))

    def simbolo(self, c):
        ic = self.col
        n = self.src[self.pos + 1] if self.pos + 1 < len(self.src) else "\0"
        par = c + n
        if par in DOBLES:
            self.toks.append(Token(DOBLES[par], par, self.ln, ic))
            self.pos += 2
            self.col += 2
            return True
        tipo = SIMPLES.get(c)
        if tipo is None:
            return False
        self.toks.append(Token(tipo, c, self.ln, ic))
        self.pos += 1
        self.col += 1
        return True