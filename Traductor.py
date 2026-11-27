SALTOS = [">", "<", ">=", "<=", "==", "!="]
TIPOS_C = {"int": "int", "float": "double", "string": "string", "bool": "bool"}


def buscar_etiquetas(cuads):
    lugar = {}
    for i, q in enumerate(cuads):
        if len(q) > 4 and q[4] != "":
            for e in q[4].split(","):
                lugar[e] = i
    return lugar


def tipo_de(x, tipos):
    if x in tipos:
        return tipos[x]
    if x.startswith('"'):
        return "string"
    if "." in x:
        return "float"
    return "int"


def traducir(cuads):
    tipos = {}
    for q in cuads:
        op, a, b, r = q[:4]
        if op == "TYPE":
            tipos[r] = a
        elif op == "=" and r not in tipos:
            tipos[r] = tipo_de(a, tipos)
        elif op in ["+", "-", "*", "/"]:
            ta = tipo_de(a, tipos)
            tb = tipo_de(b, tipos)
            tipos[r] = "float" if "float" in [ta, tb] else ta

    out = []
    out.append("#include <iostream>")
    out.append("#include <string>")
    out.append("using namespace std;")
    out.append("")
    out.append("int main() {")

    for nombre in tipos:
        out.append(f"    {TIPOS_C[tipos[nombre]]} {nombre};")
    out.append("")

    for q in cuads:
        op, a, b, r = q[:4]
        etqs = q[4].split(",") if len(q) > 4 and q[4] != "" else []
        for e in etqs:
            out.append(f"  {e}:")

        if op == "TYPE":
            continue
        elif op == "=":
            x = f"{r} = {a};"
        elif op in ["+", "-", "*", "/"]:
            x = f"{r} = {a} {op} {b};"
        elif op == "EMIT":
            x = f"cout << {a};"
        elif op == "IN":
            x = f"cin >> {a};"
        elif op == "CAST":
            if b == "string":
                x = f"{r} = to_string({a});"
            else:
                x = f"{r} = ({TIPOS_C[b]}){a};"
        elif op == "_":
            x = f"goto {r};"
        elif op in SALTOS:
            x = f"if ({a} {op} {b}) goto {r};"
        else:
            x = ";"

        out.append(f"    {x}")

    out.append("    return 0;")
    out.append("}")
    return "\n".join(out)