import re

# Mapeo de tipos y operadores
TIPOS_C = {
    "int": "int",
    "float": "double",
    "string": "string",
    "bool": "bool",
}

OPS_BIN = {
    "+", "-", "*", "/",
    "==", "!=", "<", ">", "<=", ">=",
    "&&", "||",
}

OPS_REL = {"==", "!=", "<", ">", "<=", ">="}
BAJA_PREC_COUT = {"||", "&&", "==", "!=", "<", ">", "<=", ">="}

PREC = {
    "||": 1,
    "&&": 2,
    "==": 3, "!=": 3,
    "<": 4, ">": 4, "<=": 4, ">=": 4,
    "+": 5, "-": 5,
    "*": 6, "/": 6,
}

TEMP_RE = re.compile(r"^T\d+$")


# Guarda datos de una expresión reconstruida
class ExprInfo:
    def __init__(self, code, prec=8, tipo=None, op="ATOM", parts=None, deps=None):
        self.code = code
        self.prec = prec
        self.tipo = tipo
        self.op = op
        self.parts = parts
        self.deps = deps if deps is not None else set()


class Traductor:
    def __init__(self):
        self.tipos = {}
        self.declaradas = set()
        self.exprs = {}
        self.cuads = []
        self.etq_pos = {}
        self.temps_materializados = set()

    # Inferencia de tipos y normalización de cuádruplos
    def tipo_cpp(self, tipo):
        return TIPOS_C.get(tipo, "int")

    def es_temp(self, nombre):
        return bool(TEMP_RE.match(nombre)) and nombre not in self.declaradas

    def tipo_de(self, val):
        if val is None:
            return None
        s = str(val).strip()
        if s in ("", "_"):
            return None
        if s in self.exprs:
            return self.exprs[s].tipo
        if s in self.tipos:
            return self.tipos[s]
        if s.startswith('"') and s.endswith('"'):
            return "string"
        if s in ("true", "false"):
            return "bool"
        try:
            int(s)
            return "int"
        except ValueError:
            pass
        try:
            float(s)
            return "float"
        except ValueError:
            pass
        return None

    def get_expr(self, val):
        s = str(val).strip()
        if s in self.exprs:
            return self.exprs[s]
        if s.startswith('"') and s.endswith('"'):
            return ExprInfo(s, 8, "string", "LIT_STRING", deps=set())
        deps = {s} if s and not s[0].isdigit() and s not in ("true", "false", "_") else set()
        return ExprInfo(s, 8, self.tipo_de(s), "ATOM", deps=deps)

    def _invalidar_deps(self, var_modificada, out, ind):
        for t_nombre, info in list(self.exprs.items()):
            if var_modificada in info.deps and t_nombre not in self.temps_materializados:
                t_cpp = self.tipo_cpp(info.tipo or "int")
                out.append(f"{ind}{t_cpp} {t_nombre} = {info.code};")
                self.temps_materializados.add(t_nombre)
                self.tipos[t_nombre] = info.tipo or "int"
                self.exprs[t_nombre] = ExprInfo(t_nombre, 8, info.tipo, "ATOM", deps={t_nombre})

    def _normalizar(self, entrada):
        norm = []
        for item in entrada:
            if len(item) == 6 and isinstance(item[0], int):
                _, etq, op, a1, a2, res = item
            elif len(item) == 5:
                op, a1, a2, res, etq = item
            else:
                op, a1, a2, res = item[:4]
                etq = ""
            etqs = [e.strip() for e in str(etq or "").split(",") if e.strip()]
            norm.append((
                etqs,
                str(op).strip(),
                str(a1).strip(),
                str(a2).strip(),
                str(res).strip(),
            ))
        return norm

    # Reconstruye expresiones y casts de C++ desde temporales
    def _traducir_cast(self, origen_expr, dest_tipo):
        origen = origen_expr.tipo
        val = origen_expr.code

        if dest_tipo == "string":
            if origen == "string":
                return val
            if origen == "bool":
                return f'({val} ? string("true") : string("false"))'
            return f"to_string({val})"

        if origen == "string":
            if dest_tipo == "int":
                return f"stoi({val})"
            if dest_tipo == "float":
                return f"stod({val})"
            if dest_tipo == "bool":
                return f'({val} == "true")'

        return f"static_cast<{self.tipo_cpp(dest_tipo)}>({val})"

    def _evaluar_temp(self, op, a1, a2, res):
        if op == "!":
            e1 = self.get_expr(a1)
            code = f"!({e1.code})" if e1.prec < 7 else f"!{e1.code}"
            self.exprs[res] = ExprInfo(code, 7, "bool", "!", deps=set(e1.deps))
            return

        if op == "CAST":
            e1 = self.get_expr(a1)
            code = self._traducir_cast(e1, a2)
            self.exprs[res] = ExprInfo(code, 8, a2, "CAST", deps=set(e1.deps))
            return

        if op == "-" and a1 == "0":
            e2 = self.get_expr(a2)
            code = f"-({e2.code})" if e2.prec < 7 else f"-{e2.code}"
            self.exprs[res] = ExprInfo(code, 7, e2.tipo or "int", "UNARY_-", deps=set(e2.deps))
            return

        e1 = self.get_expr(a1)
        e2 = self.get_expr(a2)
        p_actual = PREC[op]

        izq = e1.code
        if e1.prec < p_actual or (op == "||" and e1.op == "&&"):
            izq = f"({izq})"

        der = e2.code
        no_asoc = op in ("-", "/", "==", "!=", "<", ">", "<=", ">=")
        if e2.prec < p_actual or (e2.prec == p_actual and no_asoc) or (op == "||" and e2.op == "&&"):
            der = f"({der})"

        if op in BAJA_PREC_COUT:
            tipo = "bool"
        elif op == "+" and (e1.tipo == "string" or e2.tipo == "string"):
            tipo = "string"
        elif e1.tipo == "float" or e2.tipo == "float":
            tipo = "float"
        else:
            tipo = e1.tipo or e2.tipo or "int"

        if op == "+" and tipo == "string" and e1.op == "LIT_STRING":
            izq = f"string({izq})"

        parts = None
        if op == "+" and tipo == "string":
            p1 = e1.parts if e1.parts is not None else [e1.code]
            p2 = e2.parts if e2.parts is not None else [e2.code]
            parts = p1 + p2

        deps = set(e1.deps) | set(e2.deps)
        self.exprs[res] = ExprInfo(f"{izq} {op} {der}", p_actual, tipo, op, parts, deps)

    def _es_quad_temp(self, q):
        _, op, _, _, res = q
        if not self.es_temp(res):
            return False
        if op in ("!", "CAST"):
            return True
        if op in OPS_BIN and not res.startswith("salto"):
            return True
        return False

    def _construir_cond(self, op, a1, a2):
        if op == "==" and a2 == "true":
            e1 = self.get_expr(a1)
            if e1.tipo == "bool":
                return e1.code
        e1 = self.get_expr(a1)
        e2 = self.get_expr(a2)
        p = PREC[op]
        izq = f"({e1.code})" if e1.prec < p else e1.code
        der = f"({e2.code})" if e2.prec <= p and e2.prec < 8 else e2.code
        return f"{izq} {op} {der}"

    # Detecta bloques de ciclos y condicionales según los saltos
    def _detectar_for(self, i, fin):
        _, op, a1, _, var = self.cuads[i]
        if op != "=" or var in self.declaradas or self.es_temp(var):
            return None

        k = i + 1
        while k < fin and not self.cuads[k][0] and self._es_quad_temp(self.cuads[k]):
            k += 1

        if k + 1 >= fin:
            return None

        etqs_k, op_k, a1_k, a2_k, res_k = self.cuads[k]
        _, op_k1, _, _, etq_fin = self.cuads[k + 1]
        if not etqs_k or op_k != "<=" or a1_k != var or not res_k.startswith("salto"):
            return None
        if op_k1 != "_" or etq_fin not in self.etq_pos:
            return None

        pos_fin = self.etq_pos[etq_fin]
        if pos_fin >= fin or pos_fin < k + 4:
            return None
        if self.cuads[pos_fin][1] != "Fin":
            return None

        _, op_b1, _, _, back_etq = self.cuads[pos_fin - 1]
        _, op_b2, t_inc, _, var_b = self.cuads[pos_fin - 2]
        _, op_b3, var_c, uno, t_inc_c = self.cuads[pos_fin - 3]

        if op_b1 != "_" or back_etq not in etqs_k:
            return None
        if op_b2 != "=" or var_b != var:
            return None
        if op_b3 != "+" or var_c != var or uno != "1" or t_inc_c != t_inc:
            return None

        return (var, a1, k, a2_k, pos_fin)

    def _detectar_while(self, i, fin):
        etqs_i = self.cuads[i][0]
        if not etqs_i:
            return None

        pos_back = None
        for etq_ini in etqs_i:
            for j in range(i + 1, fin):
                _, op_j, _, _, res_j = self.cuads[j]
                if op_j == "_" and res_j == etq_ini and j + 1 < fin and self.cuads[j + 1][1] == "Fin":
                    pos_back = j
                    break
            if pos_back is not None:
                break

        if pos_back is None:
            return None

        pos_fin = pos_back + 1
        etqs_fin = self.cuads[pos_fin][0]

        k = i
        while k < pos_back and self._es_quad_temp(self.cuads[k]):
            k += 1

        if k + 1 >= pos_back:
            return None

        _, op_k, a1_k, a2_k, res_k = self.cuads[k]
        _, op_k1, _, _, target_fin = self.cuads[k + 1]
        if op_k not in OPS_REL or not res_k.startswith("salto"):
            return None
        if op_k1 != "_" or target_fin not in etqs_fin:
            return None

        return (k, op_k, a1_k, a2_k, pos_back, pos_fin)

    def _detectar_if(self, i, fin):
        _, op, a1, a2, etq_si = self.cuads[i]
        if op not in OPS_REL or not etq_si.startswith("salto") or etq_si not in self.etq_pos:
            return None

        pos_si = self.etq_pos[etq_si]
        if pos_si <= i or pos_si >= fin:
            return None

        _, op_prev, _, _, etq_fin = self.cuads[pos_si - 1]
        if op_prev != "_" or etq_fin not in self.etq_pos:
            return None

        pos_fin = self.etq_pos[etq_fin]
        if pos_fin < pos_si or pos_fin >= fin or self.cuads[pos_fin][1] != "Fin":
            return None

        return (op, a1, a2, pos_si, pos_fin)

    # Traduce un rango de cuádruplos a líneas indentadas de C++
    def _formatear_emit(self, arg):
        e = self.get_expr(arg)
        if e.parts is not None:
            return e.parts
        if e.op in BAJA_PREC_COUT:
            return [f"({e.code})"]
        return [e.code]

    def _traducir_rango(self, inicio, fin, nivel):
        ind = "    " * nivel
        out = []
        i = inicio

        while i < fin:
            etqs, op, a1, a2, res = self.cuads[i]

            info_for = self._detectar_for(i, fin)
            if info_for is not None:
                var, init_val, k, lim_val, pos_fin = info_for
                init_cpp = self.get_expr(init_val).code
                for t_idx in range(i + 1, k):
                    _, t_op, t_a1, t_a2, t_res = self.cuads[t_idx]
                    self._evaluar_temp(t_op, t_a1, t_a2, t_res)
                lim_cpp = self.get_expr(lim_val).code
                prev_tipo = self.tipos.get(var)
                self.tipos[var] = "int"
                out.append(f"{ind}for (int {var} = {init_cpp}; {var} <= {lim_cpp}; {var}++) {{")
                out.extend(self._traducir_rango(k + 2, pos_fin - 3, nivel + 1))
                out.append(f"{ind}}}")
                if prev_tipo is None:
                    self.tipos.pop(var, None)
                else:
                    self.tipos[var] = prev_tipo
                i = pos_fin + 1
                continue

            info_while = self._detectar_while(i, fin)
            if info_while is not None:
                k, op_k, a1_k, a2_k, pos_back, pos_fin = info_while
                for t_idx in range(i, k):
                    _, t_op, t_a1, t_a2, t_res = self.cuads[t_idx]
                    self._evaluar_temp(t_op, t_a1, t_a2, t_res)
                cond_cpp = self._construir_cond(op_k, a1_k, a2_k)
                out.append(f"{ind}while ({cond_cpp}) {{")
                out.extend(self._traducir_rango(k + 2, pos_back, nivel + 1))
                out.append(f"{ind}}}")
                i = pos_fin + 1
                continue

            info_if = self._detectar_if(i, fin)
            if info_if is not None:
                op_c, a1_c, a2_c, pos_si, pos_fin = info_if
                cond_cpp = self._construir_cond(op_c, a1_c, a2_c)
                out.append(f"{ind}if ({cond_cpp}) {{")
                out.extend(self._traducir_rango(pos_si, pos_fin, nivel + 1))
                if pos_si - 1 > i + 1:
                    out.append(f"{ind}}} else {{")
                    out.extend(self._traducir_rango(i + 1, pos_si - 1, nivel + 1))
                out.append(f"{ind}}}")
                i = pos_fin + 1
                continue

            if self._es_quad_temp(self.cuads[i]):
                self._evaluar_temp(op, a1, a2, res)
                i += 1
                continue

            if op == "TYPE":
                self.tipos[res] = a1
                t_cpp = self.tipo_cpp(a1)
                k = i + 1
                while k < fin and not self.cuads[k][0] and self._es_quad_temp(self.cuads[k]):
                    k += 1
                if k < fin and not self.cuads[k][0] and self.cuads[k][1] in ("=", "CAST") and self.cuads[k][4] == res:
                    for t_idx in range(i + 1, k):
                        _, t_op, t_a1, t_a2, t_res = self.cuads[t_idx]
                        self._evaluar_temp(t_op, t_a1, t_a2, t_res)
                    _, op_init, a1_init, a2_init, _ = self.cuads[k]
                    if op_init == "CAST":
                        rhs = self._traducir_cast(self.get_expr(a1_init), a2_init)
                    else:
                        rhs = self.get_expr(a1_init).code
                    out.append(f"{ind}{t_cpp} {res} = {rhs};")
                    i = k + 1
                else:
                    out.append(f"{ind}{t_cpp} {res};")
                    i += 1
                continue

            if op == "=":
                rhs = self.get_expr(a1).code
                self._invalidar_deps(res, out, ind)
                if res not in self.tipos:
                    self.tipos[res] = self.tipo_de(a1) or "int"
                out.append(f"{ind}{res} = {rhs};")
                i += 1
                continue

            if op == "CAST":
                rhs = self._traducir_cast(self.get_expr(a1), a2)
                self._invalidar_deps(res, out, ind)
                out.append(f"{ind}{res} = {rhs};")
                i += 1
                continue

            if op == "IN":
                self._invalidar_deps(a1, out, ind)
                out.append(f"{ind}cin >> {a1};")
                i += 1
                continue

            if op == "EMIT":
                partes = self._formatear_emit(a1)
                j = i + 1
                while j < fin and not self.cuads[j][0] and self.cuads[j][1] == "EMIT":
                    partes.extend(self._formatear_emit(self.cuads[j][2]))
                    j += 1
                cadena = " << ".join(partes)
                out.append(f"{ind}cout << {cadena} << endl;")
                i = j
                continue

            if op == "Fin":
                i += 1
                continue

            i += 1

        return out

    # Arma el archivo final de C++ con sus includes y main()
    def traducir(self, entrada):
        self.tipos = {}
        self.declaradas = set()
        self.exprs = {}
        self.etq_pos = {}
        self.temps_materializados = set()

        if not entrada:
            return "\n".join([
                "#include <iostream>",
                "#include <string>",
                "using namespace std;",
                "",
                "int main() {",
                "    return 0;",
                "}",
            ])

        self.cuads = self._normalizar(entrada)
        for idx, (etqs, op, a1, _, res) in enumerate(self.cuads):
            for e in etqs:
                self.etq_pos[e] = idx
            if op == "TYPE" and res and res != "_":
                self.declaradas.add(res)
                self.tipos[res] = a1

        cuerpo = self._traducir_rango(0, len(self.cuads), 1)

        out = [
            "#include <iostream>",
            "#include <string>",
            "using namespace std;",
            "",
            "int main() {",
        ]
        out.extend(cuerpo)
        out.append("    return 0;")
        out.append("}")
        return "\n".join(out)


# Genera cuádruplos desde Symbiote y los traduce a C++
def traducir(entrada):
    if isinstance(entrada, str):
        import Cuadruples
        Cuadruples.procesar_symbiote(entrada)
        entrada = Cuadruples.cuadruplos
    return Traductor().traducir(entrada)