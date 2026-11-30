# -*- coding: utf-8 -*-
"""Adapta los apuntes al programa de la convocatoria de 2026 (BOE-A-2026-24839, anexo VII).

Los generadores de `temas/` se escribieron con el programa de 2025 (BOE-A-2025-26262). En 2026:
- III.1 pierde «La Administración electrónica. Acceso electrónico de los ciudadanos a los
  servicios públicos», que pasa al tema nuevo IV.12 (con los asistentes de IA).
- IV.1 reúne los antiguos IV.1 (fuentes, jerarquía) y IV.2 (la ley, reserva de ley,
  decreto-ley y decreto legislativo).
- Los antiguos IV.3 a IV.12 pasan a ser IV.2 a IV.11; IV.13 sigue igual.

Los ids internos no cambian (el progreso, los resaltados y los registros van por id):
IV.1 = B4T01, IV.2-IV.11 = B4T03-B4T12, IV.12 = B4T14 (nuevo), IV.13 = B4T13. El antiguo
B4T02 (la ley) se publica DENTRO de B4T01 como bloques IV a VII (`fusionar`).

`Tema.publicar()` (plantilla.py) llama a `adaptar` en todos los temas y a `fusionar` en B4T01.
`adaptar` es idempotente (marca `programa: "2026"`).
"""
import re

REF_ANT = "BOE-A-2025-26262"
REF = "BOE-A-2026-24839"
PARTES = {"B4T01": ["B4T02"]}          # tema → partes que van dentro (en este orden)
PARTE_DE = {p: t for t, ps in PARTES.items() for p in ps}
DESPLAZA = {"B4T02": 3}               # bloques de la parte: I → IV, II → V…
PREFIJO = {"B4T02": "L"}              # ids de apartado de la parte: s1 → Ls1
NO_TOCAR = {"id", "group", "number", "codigo", "cargado", "section", "target", "programa"}
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def nuevo_iv(n):
    """Número de 2026 de un tema del bloque IV de 2025."""
    return {1: 1, 2: 1, 13: 13}.get(n, n - 1)


def _mapa(o, f):
    if isinstance(o, str): return f(o)
    if isinstance(o, list): return [_mapa(x, f) for x in o]
    if isinstance(o, dict): return {k: (v if k in NO_TOCAR else _mapa(v, f)) for k, v in o.items()}
    return o


def _cabecera(s, id, programa):
    def r(m):
        if id in PARTE_DE:
            return (f"**Esta parte** (el tema IV.2 del programa de 2025) desarrolla, del epígrafe oficial del tema IV.1 "
                    f"({REF}, anexo VII, Bloque IV, tema 1):\n> La ley. Tipos de leyes. Reserva de ley. "
                    f"Disposiciones del Gobierno con fuerza de ley: decreto-ley y decreto legislativo.")
        b, n = programa[id]["c"].split(".")
        return f"**Epígrafe oficial** ({REF}, anexo VII, Bloque {b}, tema {n}):\n> {programa[id]['l']}"
    return re.sub(r"\*\*Epígrafe oficial\*\* \(" + REF_ANT + r", anexo VII, Bloque [IVX]+, tema \d+\):\n> [^\n]*", r, s)


def _remisiones_temas(s, id):
    """«tema IV.12» → «tema IV.11», etc. En B4T01 la antigua IV.2 está en el propio tema."""
    def uno(n, art):
        if id == "B4T01" and n == 2:
            return {"el ": "los bloques IV a VII de este tema", "del ": "de los bloques IV a VII de este tema"}.get(art, "bloques IV a VII de este tema")
        return None

    def r(m):
        art, pal, ast, a, b = m.group(1) or "", m.group(2), m.group(3), int(m.group(4)), m.group(5)
        especial = uno(a, art)
        if especial and not b: return especial
        out = f"{art}{pal}{ast}IV.{nuevo_iv(a)}"
        if b:
            nb = nuevo_iv(int(b))
            out = f"{art}{pal}{ast}IV.{nuevo_iv(a)}" + ("" if nb == nuevo_iv(a) else f" y IV.{nb}")
            if pal == "temas " and nb == nuevo_iv(a): out = f"{art}tema {ast}IV.{nuevo_iv(a)}"
        return out
    return re.sub(r"(el |del )?(temas? )(\**)IV\.(\d+)(?: y IV\.(\d+))?", r, s)


def adaptar(data, programa):
    if data.get("programa") == "2026": return data
    id = data["id"]
    f = lambda s: _cabecera(_remisiones_temas(s, id), id, programa)
    for k, v in list(data.items()):
        if k not in NO_TOCAR: data[k] = _mapa(v, f)
    if id in programa:
        c = programa[id]["c"]
        data["codigo"], data["number"] = c, int(c.split(".")[1])
    data["programa"] = "2026"
    return data


def _renumera_bloques(s, d):
    """Romanos de bloque de la parte (I → IV…): títulos, remisiones «→ II.3», «→ Siguiente: II.»,
    celdas «| **I** |» y «| I. …», «(II)» y el subtítulo «· II. …». No toca «Título I» ni «→ tema I.5»."""
    R = lambda r: ROM[ROM.index(r) + d]
    s = re.sub(r"→ (Siguiente: )?(I|II|III|IV)(?=\.)", lambda m: "→ " + (m.group(1) or "") + R(m.group(2)), s)
    s = re.sub(r"\| \*\*(I|II|III|IV)\*\* \|", lambda m: f"| **{R(m.group(1))}** |", s)
    s = re.sub(r"\| (I|II|III|IV)\. ", lambda m: f"| {R(m.group(1))}. ", s)
    s = re.sub(r"\((I|II|III|IV)([,)])", lambda m: f"({R(m.group(1))}{m.group(2)}", s)
    s = re.sub(r"(^|: |· )(I|II|III|IV)\. ", lambda m: m.group(1) + R(m.group(2)) + ". ", s)
    return s


def fusionar(host, parte):
    """Une la parte (antiguo B4T02) al tema (B4T01): bloques IV a VII, antes del cierre."""
    if any(s["id"].startswith(PREFIJO[parte["id"]]) for s in host["sections"]): return host
    pid, d, pre = parte["id"], DESPLAZA[parte["id"]], PREFIJO[parte["id"]]
    assert pid not in str(parte["sections"]), "la parte enlaza a su propio id"
    secs = []
    for s in parte["sections"]:
        t = s["title"]
        if s["id"] == "s0": t = "Mapa de la segunda parte: la ley (bloques IV a VII)"
        elif t.startswith("Cierre"): t = "Cierre de la segunda parte (bloques IV a VII). " + t.split(". ", 1)[-1]
        else: t = re.sub(r"^(I|II|III|IV)(?=[. ])", lambda m: ROM[ROM.index(m.group(1)) + d], t)
        secs.append(dict(s, id=pre + s["id"], title=t, body=_renumera_bloques(s["body"], d)))
    k = next(k for k, s in enumerate(secs) if s["title"].startswith("Cierre"))
    secs, cierre2 = secs[:k], secs[k:]
    hs = host["sections"]
    i = next(k for k, s in enumerate(hs) if s["title"].startswith("Cierre"))
    cierre = [dict(s, title="Cierre de la primera parte (bloques I a III). " + s["title"].split(". ", 1)[-1]) for s in hs[i:]]
    hs0 = [dict(s) for s in hs[:i]]
    nota = ("+> **Desde la convocatoria de 2026** este tema reúne los antiguos temas IV.1 y IV.2: "
            "**bloques I a III**, las fuentes y su jerarquía; **bloques IV a VII**, la ley y sus tipos, la reserva de ley, "
            "el decreto legislativo y el decreto-ley (la segunda parte empieza en su propio mapa, «Mapa de la segunda parte», justo antes de → IV.1).")
    b = hs0[0]["body"]
    j = b.find("\n", b.find("\n> ") + 1)
    hs0[0]["body"] = (b + "\n\n" + nota) if j < 0 else b[:j] + "\n\n" + nota + b[j:]
    host["sections"] = hs0 + secs + cierre + cierre2
    host["title"] = "Fuentes del derecho administrativo; jerarquía; la ley, tipos y reserva; decreto-ley y decreto legislativo"
    sub = _renumera_bloques(parte["subtitle"], d)
    host["subtitle"] = "Primera parte (I a III) — " + host["subtitle"] + " Segunda parte (IV a VII) — " + sub
    host["etiquetas"] = host["etiquetas"] + [e for e in parte["etiquetas"] if e not in host["etiquetas"]]
    host["glossary"] = host["glossary"] + [dict(g, section=pre + g["section"]) for g in parte["glossary"]]
    host["timeline"] = host["timeline"] + [dict(h, target=pre + h["target"]) for h in parte["timeline"]]
    host["flashcards"] = host["flashcards"] + parte["flashcards"]
    host["questions"] = host["questions"] + parte["questions"]
    return host
