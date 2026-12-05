import re

pila = []
postfijo = []
cuadruplos = []
temp_id = 1
label_id = 1


def convertir_a_postfijo(y_expression):
    global pila, postfijo

    e = list(y_expression)

    pila = []
    postfijo = []
    e_priority = 0
    p_priority = 0

    for i in range(len(e)):
        if e[i] == ' ':
            continue

        if e[i] not in ('+', '-', '/', '*', '=', '(', ')'):
            postfijo.append(e[i])
            continue
        elif e[i] == '(' or e[i] == ')':
            e_priority = 1
        elif e[i] == '*' or e[i] == '/':
            e_priority = 2
        elif e[i] == '+' or e[i] == '-':
            e_priority = 3

        if not pila:
            pila.append(e[i])
            continue
        elif pila and pila[-1] == '(':
            p_priority = 1
        elif pila and (pila[-1] == '*' or pila[-1] == '/'):
            p_priority = 2
        elif pila and (pila[-1] == '+' or pila[-1] == '-'):
            p_priority = 3

        match p_priority:
            case 1:
                if e[i] == ')':
                    while pila and pila[-1] != "(":
                        postfijo.append(pila.pop())
                    if pila and pila[-1] == '(':
                        pila.pop()
                else:
                    pila.append(e[i])

            case 2:
                match e_priority:
                    case 1:
                        if e[i] == '(':
                            pila.append(e[i])
                        elif e[i] == ')':
                            while pila and pila[-1] != '(':
                                postfijo.append(pila.pop())
                            if pila and pila[-1] == '(':
                                pila.pop()
                    case 2:
                        postfijo.append(pila.pop())
                        pila.append(e[i])
                    case 3:
                        postfijo.append(pila.pop())
                        pila.append(e[i])

            case 3:
                match e_priority:
                    case 1:
                        if e[i] == '(':
                            pila.append(e[i])
                        elif e[i] == ')':
                            while pila and pila[-1] != '(':
                                postfijo.append(pila.pop())
                            if pila and pila[-1] == '(':
                                pila.pop()
                    case 2:
                        pila.append(e[i])
                    case 3:
                        postfijo.append(pila.pop())
                        pila.append(e[i])

    while pila:
        elem = pila.pop()
        if elem not in ('(', ')'):
            postfijo.append(elem)


def operacion_cuadruplos():
    global pila, postfijo, cuadruplos, temp_id

    pila = []

    for i in range(len(postfijo)):
        if postfijo[i] not in ('+', '-', '/', '*'):
            pila.append(postfijo[i])
        else:
            operador = postfijo[i]
            num2 = pila.pop()
            num1 = pila.pop()

            nombre_temp = "T" + str(temp_id)
            temp_id += 1

            cuadruplos.append(
                (operador, num1, num2, nombre_temp)
            )

            pila.append(nombre_temp)

    return pila[-1] if pila else ""


def anti_op(cond):
    match cond:
        case "<":
            return ">="
        case ">":
            return "<="
        case "==":
            return "!="
        case "!=":
            return "=="
        case "<=":
            return ">"
        case ">=":
            return "<"
        case _:
            return cond


def separar_condicion(cond):
    cond = cond.replace(" ", "")
    operadores = [">=", "<=", "==", "!=", ">", "<"]

    for op in operadores:
        if op in cond:
            partes = cond.split(op)
            return partes[0], op, partes[1]

    return "", "", ""


def tokenizar(expresion):
    return re.findall(r'"[^"]*"|[A-Za-z0-9_.]+|\S', expresion)


def tokenizar_cond(expresion):
    return re.findall(r'"[^"]*"|>=|<=|==|!=|&&|\|\||[A-Za-z0-9_.]+|[()+\-*/<>!]', expresion)


def quitar_parens_externos(toks):
    while len(toks) >= 2 and toks[0] == "(" and toks[-1] == ")":
        nivel = 0
        cierra_al_final = True
        for i, t in enumerate(toks):
            if t == "(":
                nivel += 1
            elif t == ")":
                nivel -= 1
                if nivel == 0 and i < len(toks) - 1:
                    cierra_al_final = False
                    break
        if cierra_al_final and nivel == 0:
            toks = toks[1:-1]
        else:
            break
    return toks


def evaluar_expr_completa(expresion):
    global cuadruplos, temp_id

    toks = tokenizar_cond(expresion)
    pos = [0]

    def actual():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def consumir():
        t = actual()
        pos[0] += 1
        return t

    def nuevo_temp():
        global temp_id
        nombre = "T" + str(temp_id)
        temp_id += 1
        return nombre

    def parse_bin(sub, ops):
        izq = sub()
        while actual() in ops:
            op = consumir()
            der = sub()
            t = nuevo_temp()
            cuadruplos.append((op, izq, der, t))
            izq = t
        return izq

    def parse_or():
        return parse_bin(parse_and, ("||",))

    def parse_and():
        return parse_bin(parse_eq, ("&&",))

    def parse_eq():
        return parse_bin(parse_cmp, ("==", "!="))

    def parse_cmp():
        return parse_bin(parse_add, (">=", "<=", ">", "<"))

    def parse_add():
        return parse_bin(parse_mul, ("+", "-"))

    def parse_mul():
        return parse_bin(parse_unary, ("*", "/"))

    def parse_unary():
        if actual() == "!":
            consumir()
            val = parse_unary()
            t = nuevo_temp()
            cuadruplos.append(("!", val, "_", t))
            return t
        if actual() == "-":
            consumir()
            val = parse_unary()
            t = nuevo_temp()
            cuadruplos.append(("-", "0", val, t))
            return t
        return parse_cast()

    def parse_cast():
        val = parse_atom()
        while actual() == "as":
            consumir()
            tipo = consumir() or ""
            t = nuevo_temp()
            cuadruplos.append(("CAST", val, tipo, t))
            val = t
        return val

    def parse_atom():
        if actual() == "(":
            consumir()
            val = parse_or()
            if actual() == ")":
                consumir()
            return val
        return consumir() or ""

    return parse_or()


def evaluar_condicion(cond):
    toks = quitar_parens_externos(tokenizar_cond(cond))
    ops_rel = (">=", "<=", "==", "!=", ">", "<")
    if (
        len(toks) == 3
        and toks[1] in ops_rel
        and toks[0] not in ("(", ")", "!")
        and toks[2] not in ("(", ")", "!")
    ):
        return toks[0], toks[1], toks[2]

    res = evaluar_expr_completa(cond)
    return res, "==", "true"


def con_etq(q, etq):
    actual = q[4] if len(q) > 4 else ""
    return q[:4] + ((actual + "," + etq) if actual else etq,)


def siguiente_es_else(lineas, i):
    for l in lineas[i + 1:]:
        t = l.strip()
        if t == "" or t.startswith("//") or t == "{":
            continue
        return t.startswith("else")
    return False


def procesar_symbiote(codigo_fuente):
    global cuadruplos, label_id, temp_id

    cuadruplos = []
    label_id = 1
    temp_id = 1

    pila_saltos = []
    codigo_fuente = re.sub(r"^[ \t]*\}[ \t]*(?=\S)", "}\n", codigo_fuente, flags=re.M)
    lineas = codigo_fuente.split("\n")

    pendiente = []
    marca = 0

    for i, linea in enumerate(lineas):
        linea = linea.strip()

        if pendiente and len(cuadruplos) > marca:
            for etq in pendiente:
                cuadruplos[marca] = con_etq(cuadruplos[marca], etq)
            pendiente = []

        if linea == "" or linea.startswith("//"):
            continue

        elif "ITS DANGEROUS TO GO ALONE" in linea:
            continue

        elif linea == "{":
            continue

        # VARIABLES
        elif linea.startswith("let "):
            partes = linea.replace(";", "").split("=", 1)

            declaracion = partes[0].strip()
            datos = declaracion.replace("let ", "").split("be")

            nombre_var = datos[0].strip()
            tipo_var = datos[1].strip()

            cuadruplos.append(
                ("TYPE", tipo_var, "_", nombre_var)
            )

            if len(partes) > 1:
                expresion = partes[1].strip()
                resultado = evaluar_expr_completa(expresion)

                cuadruplos.append(
                    ("=", resultado, "_", nombre_var)
                )

        # OUTPUT
        elif linea.startswith("emit"):
            expresion = linea[linea.find("(") + 1:linea.rfind(")")].strip()
            resultado = evaluar_expr_completa(expresion)
            cuadruplos.append(
                ("EMIT", resultado, "_", "_")
            )

        # INPUT
        elif linea.startswith("in("):
            expresion = linea[linea.find("(") + 1:linea.rfind(")")].strip()

            cuadruplos.append(
                ("IN", expresion, "_", "_")
            )

        # ELSE
        elif linea.startswith("else"):
            continue

        # CONDITION IF
        elif linea.startswith("if"):
            etq_si = "salto" + str(label_id)
            etq_fin = "salto" + str(label_id + 1)
            label_id += 2

            cond = linea[linea.find("(") + 1:linea.rfind(")")]
            arg1, op, arg2 = evaluar_condicion(cond)

            cuadruplos.append(
                (op, arg1, arg2, etq_si)
            )

            pila_saltos.append(
                ["IF", etq_si, etq_fin, len(cuadruplos), None]
            )

        # CYCLE WHILE
        elif linea.startswith("while"):
            etq_ini = "salto" + str(label_id)
            etq_cuerpo = "salto" + str(label_id + 1)
            etq_fin = "salto" + str(label_id + 2)
            label_id += 3

            if "(" in linea and ")" in linea:
                cond = linea[linea.find("(") + 1:linea.rfind(")")]
            else:
                cond = linea[len("while"):].replace("{", "").strip()

            inicio_cond = len(cuadruplos)
            arg1, op, arg2 = evaluar_condicion(cond)

            cuadruplos.append((op, arg1, arg2, etq_cuerpo))
            cuadruplos[inicio_cond] = con_etq(cuadruplos[inicio_cond], etq_ini)
            cuadruplos.append(("_", "_", "_", etq_fin))

            if pendiente and len(cuadruplos) > marca:
                for etq in pendiente:
                    cuadruplos[marca] = con_etq(cuadruplos[marca], etq)
                pendiente = []

            pendiente = [etq_cuerpo]
            marca = len(cuadruplos)

            pila_saltos.append(["WHILE", etq_ini, etq_fin])

        # CYCLE FOR
        elif linea.startswith("for"):
            m = re.match(r"for\s+(\w+)\s+in\s+(.+?)\s+to\s+(.+?)\s*\{?\s*$", linea)
            if not m:
                continue

            var = m.group(1)

            inicio = evaluar_expr_completa(m.group(2))
            cuadruplos.append(("=", inicio, "_", var))

            limite = evaluar_expr_completa(m.group(3))

            etq_ini = "salto" + str(label_id)
            etq_cuerpo = "salto" + str(label_id + 1)
            etq_fin = "salto" + str(label_id + 2)
            label_id += 3

            cuadruplos.append(("<=", var, limite, etq_cuerpo, etq_ini))
            cuadruplos.append(("_", "_", "_", etq_fin))

            if pendiente and len(cuadruplos) > marca:
                for etq in pendiente:
                    cuadruplos[marca] = con_etq(cuadruplos[marca], etq)
                pendiente = []

            pendiente = [etq_cuerpo]
            marca = len(cuadruplos)

            pila_saltos.append(["FOR", etq_ini, etq_fin, var])

        # CLOSING
        elif linea == "}":
            if pila_saltos:
                bloque = pila_saltos[-1]

                if bloque[0] == "IF":
                    if bloque[4] is None and siguiente_es_else(lineas, i):
                        bloque[4] = len(cuadruplos)
                        continue

                    pila_saltos.pop()
                    ini = bloque[3]
                    corte = bloque[4] if bloque[4] is not None else len(cuadruplos)
                    cuerpo_si = cuadruplos[ini:corte]
                    cuerpo_no = cuadruplos[corte:]

                    fin = ("Fin", "_", "_", "_", bloque[2])
                    if cuerpo_si:
                        cuerpo_si[0] = con_etq(cuerpo_si[0], bloque[1])
                    else:
                        fin = con_etq(fin, bloque[1])

                    cuadruplos[ini:] = (
                        cuerpo_no
                        + [("_", "_", "_", bloque[2])]
                        + cuerpo_si
                        + [fin]
                    )

                else:
                    pila_saltos.pop()

                    if bloque[0] == "FOR":
                        nombre_temp = "T" + str(temp_id)
                        temp_id += 1
                        cuadruplos.append(("+", bloque[3], "1", nombre_temp))
                        cuadruplos.append(("=", nombre_temp, "_", bloque[3]))

                    cuadruplos.append(("_", "_", "_", bloque[1]))
                    cuadruplos.append(("Fin", "_", "_", "_", bloque[2]))

        # NORMAL VARIABLE ASSIGNMENT / CAST
        elif "=" in linea and ";" in linea:
            partes = linea.replace(";", "").split("=", 1)

            variable = partes[0].strip()
            expresion = partes[1].strip()

            if " as " in expresion:
                valor, tipo = expresion.split(" as ")

                cuadruplos.append(
                    ("CAST", valor.strip(), tipo.strip(), variable)
                )
            else:
                resultado = evaluar_expr_completa(expresion)

                cuadruplos.append(
                    ("=", resultado, "_", variable)
                )

    if pendiente and len(cuadruplos) > marca:
        for etq in pendiente:
            cuadruplos[marca] = con_etq(cuadruplos[marca], etq)


def generar(codigo):
    procesar_symbiote(codigo)
    filas = []
    for i, c in enumerate(cuadruplos):
        etiqueta = c[4] if len(c) > 4 else ""
        filas.append((i, etiqueta, c[0], c[1], c[2], c[3]))
    return filas


def imprimir(filas):
    print(
        f"{'IDX':<4} | {'ETIQUETA':<9} | {'OPERACION':<10} | "
        f"{'VAR1':<12} | {'VAR2':<12} | {'RESULTADO':<12}"
    )
    print("-" * 75)
    for i, etq, op, a1, a2, res in filas:
        print(
            f"{i:<4} | {etq:<9} | {op:<10} | "
            f"{str(a1):<12} | {str(a2):<12} | {str(res):<12}"
        )





codigo_fuente = """
ITS DANGEROUS TO GO ALONE, TAKE THIS
{
    let fact be int;
    let a be int;

    emit(ingresa numero);
    in(a);
    fact = ;

    while(a != 0){
        a = a - 1;
        fact = fact * a;
    }

    emit("EL factorial es" + fact)

}
"""


if __name__ == "__main__":
    imprimir(generar(codigo_fuente))