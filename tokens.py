from enum import Enum, auto


class T(Enum):
    ENTRY = auto()
    LET = auto()
    BE = auto()
    AS = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    IN = auto()
    TO = auto()
    MAKE = auto()
    RETURN = auto()
    EMIT = auto()
    INT = auto()
    FLOAT = auto()
    STRING = auto()
    BOOL = auto()
    TRUE = auto()
    FALSE = auto()
    LIT_INT = auto()
    LIT_FLOAT = auto()
    LIT_STRING = auto()
    IDENT = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    ASSIGN = auto()
    EQ = auto()
    NEQ = auto()
    LT = auto()
    GT = auto()
    LE = auto()
    GE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    ARROW = auto()
    LBRACE = auto()
    RBRACE = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    SEMI = auto()
    COMMA = auto()
    ERROR = auto()
    EOF = auto()


KEYWORDS = {T.LET, T.BE, T.AS, T.IF, T.ELSE, T.WHILE, T.FOR, T.IN, T.TO, T.MAKE, T.RETURN, T.EMIT}
TIPOS = {T.INT, T.FLOAT, T.STRING, T.BOOL}
ARIT = {T.PLUS, T.MINUS, T.STAR, T.SLASH}
REL = {T.EQ, T.NEQ, T.LT, T.GT, T.LE, T.GE}
LOGI = {T.AND, T.OR, T.NOT}
DELIM = {T.ARROW, T.LBRACE, T.RBRACE, T.LPAREN, T.RPAREN, T.SEMI}
ARR = {T.LBRACKET, T.RBRACKET, T.COMMA}


class Token:
    def __init__(self, tipo, lex, ln, col):
        self.tipo = tipo
        self.lex = lex
        self.ln = ln
        self.col = col

    def display(self):
        t = self.tipo
        if t is T.IDENT:
            return "ID(" + self.lex + ")"
        if t is T.LIT_INT:
            return "INT(" + self.lex + ")"
        if t is T.LIT_FLOAT:
            return "FLOAT(" + self.lex + ")"
        if t is T.LIT_STRING:
            return "STR(" + self.lex + ")"
        if t is T.ERROR:
            return "ERROR(" + self.lex + ")"
        if t is T.EOF:
            return "EOF"
        return self.lex

    def categoria(self):
        t = self.tipo
        if t is T.ENTRY:
            return "Entrada"
        if t in KEYWORDS:
            return "Palabra clave"
        if t in TIPOS:
            return "Tipo de dato"
        if t in (T.TRUE, T.FALSE):
            return "Literal booleana"
        if t is T.LIT_INT:
            return "Literal entera"
        if t is T.LIT_FLOAT:
            return "Literal decimal"
        if t is T.LIT_STRING:
            return "Literal cadena"
        if t is T.IDENT:
            return "Identificador"
        if t in ARIT:
            return "Operador aritmetico"
        if t is T.ASSIGN:
            return "Operador de asignacion"
        if t in REL:
            return "Operador relacional"
        if t in LOGI:
            return "Operador logico"
        if t in DELIM:
            return "Delimitador"
        if t in ARR:
            return "Arreglo"
        if t is T.ERROR:
            return "Error lexico"
        return "Desconocido"