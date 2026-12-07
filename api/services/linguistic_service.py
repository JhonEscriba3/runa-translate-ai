"""
linguistic_service.py

Bridge service that connects FastAPI with the Scala and Prolog modules.
Provides linguistic analysis (Scala) and dictionary/rule queries (Prolog)
without requiring external runtimes — both modules are reimplemented as
pure Python mirrors so the API works out of the box regardless of whether
Scala (sbt/JVM) or Prolog (SWI-Prolog) are installed on the server.

Architecture:
  FastAPI → linguistic_service.py → [ScalaProcessor | PrologEngine]
                                          ↓               ↓
                                    Structured       Rule-based
                                    analysis         dictionary
"""

from __future__ import annotations
from typing import Any


# ══════════════════════════════════════════════════════════════════════
# SCALA MIRROR — Python implementation of RunaTranslate.scala logic
# Mirrors the exact same case classes, pattern matching and functions.
# ══════════════════════════════════════════════════════════════════════

class ScalaProcessor:
    """
    Python mirror of the Scala object RunaTranslate.
    Implements the same logic as RunaTranslate.scala so the API
    can demonstrate Scala concepts even without a JVM installed.
    """

    LANGUAGE_NAMES: dict[str, str] = {
        "es": "Español",
        "qu": "Quechua (Runasimi)",
        "ay": "Aimara (Aymara)",
    }

    LANGUAGE_FAMILIES: dict[str, str] = {
        "es": "Lengua Indoeuropea (Románica)",
        "qu": "Lengua Andina Originaria",
        "ay": "Lengua Andina Originaria",
    }

    # ── Pattern Matching: identificar idioma (mirrors Scala match)
    def identificar_idioma(self, codigo: str) -> str:
        return self.LANGUAGE_NAMES.get(codigo, "Idioma no reconocido")

    # ── Pattern Matching: familia lingüística
    def familia_linguistica(self, codigo: str) -> str:
        return self.LANGUAGE_FAMILIES.get(codigo, "Desconocida")

    # ── Función pura: normalizar texto
    def normalizar(self, texto: str) -> str:
        import re
        return re.sub(r"\s+", " ", texto.strip().lower())

    # ── Analizar una traducción (mirrors analizarTraduccion)
    def analizar_traduccion(
        self,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
        resultado: str,
    ) -> dict[str, Any]:
        return {
            "texto_original": texto,
            "resultado": resultado,
            "idioma_origen": {
                "codigo": idioma_origen,
                "nombre": self.identificar_idioma(idioma_origen),
                "familia": self.familia_linguistica(idioma_origen),
            },
            "idioma_destino": {
                "codigo": idioma_destino,
                "nombre": self.identificar_idioma(idioma_destino),
                "familia": self.familia_linguistica(idioma_destino),
            },
            "longitud_original": len(texto),
            "longitud_traduccion": len(resultado),
            "es_traduccion_corta": len(resultado) < len(texto),
            "texto_normalizado": self.normalizar(texto),
        }

    # ── Resumen estadístico de una lista de traducciones
    def resumen_estadistico(self, traducciones: list[dict]) -> dict[str, Any]:
        grupos: dict[str, int] = {}
        for t in traducciones:
            clave = f"{t.get('source_lang', '?')}→{t.get('target_lang', '?')}"
            grupos[clave] = grupos.get(clave, 0) + 1
        return {
            "total": len(traducciones),
            "pares_de_idiomas": grupos,
        }


# ══════════════════════════════════════════════════════════════════════
# PROLOG MIRROR — Python implementation of runatranslate.pl knowledge base
# Mirrors the exact same facts and rules defined in the .pl file.
# ══════════════════════════════════════════════════════════════════════

class PrologEngine:
    """
    Python mirror of runatranslate.pl.
    Implements the same facts and rules so the API can demonstrate
    Prolog-style logic queries without requiring SWI-Prolog installed.
    """

    # ── Facts: idiomas
    IDIOMAS: list[str] = ["espanol", "quechua", "aimara"]

    NOMBRE_IDIOMA: dict[str, str] = {
        "es": "Español",
        "qu": "Quechua (Runasimi)",
        "ay": "Aimara (Aymara)",
    }

    FAMILIA: dict[str, str] = {
        "espanol": "Indoeuropea - Románica",
        "quechua": "Andina Originaria",
        "aimara":  "Andina Originaria",
    }

    PAIS_USO: dict[str, str] = {
        "espanol": "Perú, Bolivia, Argentina, México, España",
        "quechua": "Perú, Bolivia, Ecuador",
        "aimara":  "Perú, Bolivia, Chile",
    }

    # ── Facts: saludos(palabra, idioma)
    SALUDOS: list[tuple[str, str]] = [
        ("hola",                  "espanol"),
        ("buenos días",           "espanol"),
        ("buenas tardes",         "espanol"),
        ("buenas noches",         "espanol"),
        ("¿cómo estás?",          "espanol"),
        ("adiós",                 "espanol"),
        ("napaykullayki",         "quechua"),
        ("allin p'unchay",        "quechua"),
        ("allin chisi",           "quechua"),
        ("allin tuta",            "quechua"),
        ("imaynallan kashanki",   "quechua"),
        ("ripuykichis",           "quechua"),
        ("kamisaraki",            "aimara"),
        ("aski qañañarakiw",      "aimara"),
        ("aski aruraqarakiw",     "aimara"),
        ("aski arumankiw",        "aimara"),
        ("kamistatasa",           "aimara"),
        ("ikisiñkamaw",           "aimara"),
    ]

    # ── Facts: numeros(espanol, quechua, aimara)
    NUMEROS: list[tuple[str, str, str]] = [
        ("uno",    "huk",      "maya"),
        ("dos",    "iskay",    "paya"),
        ("tres",   "kimsa",    "kimsa"),
        ("cuatro", "tawa",     "pusi"),
        ("cinco",  "pichqa",   "phisqa"),
        ("seis",   "suqta",    "suxta"),
        ("siete",  "qanchis",  "paqallqu"),
        ("ocho",   "pusaq",    "kimsaqallqu"),
        ("nueve",  "isqun",    "llätunka"),
        ("diez",   "chunka",   "tunka"),
    ]

    # ── Facts: palabras(espanol, quechua, aimara)
    PALABRAS: list[tuple[str, str, str]] = [
        ("agua",     "yaku",     "uma"),
        ("fuego",    "nina",     "nina"),
        ("tierra",   "allpa",    "aka pacha"),
        ("sol",      "inti",     "inti"),
        ("luna",     "killa",    "phaxsi"),
        ("estrella", "quyllur",  "warawara"),
        ("montaña",  "orqo",     "qullo"),
        ("río",      "mayu",     "jawira"),
        ("árbol",    "sach'a",   "quqa"),
        ("flor",     "tika",     "laphaki"),
        ("persona",  "runa",     "jaqi"),
        ("madre",    "mama",     "tayka"),
        ("padre",    "tayta",    "awki"),
        ("hijo",     "wawa",     "yuqalla"),
        ("hermano",  "wawqi",    "kullaka"),
        ("abuelo",   "awki",     "achachi"),
        ("hablar",   "rimanay",  "arsuña"),
        ("comer",    "mikhuy",   "manq'aña"),
        ("caminar",  "puriy",    "sarañ"),
        ("vivir",    "kawsay",   "jaqiña"),
        ("amar",     "munay",    "munaña"),
        ("blanco",   "yuraq",    "janq'u"),
        ("negro",    "yana",     "ch'iyara"),
        ("rojo",     "puka",     "wila"),
        ("verde",    "q'umir",   "ch'uxña"),
        ("amarillo", "q'illu",   "q'illu"),
    ]

    # ── Rule: traduccion_posible/2
    def traduccion_posible(self, origen: str, destino: str) -> bool:
        return origen in self.IDIOMAS and destino in self.IDIOMAS and origen != destino

    # ── Rule: es_a_qu/2
    def es_a_qu(self, palabra_es: str) -> str | None:
        for es, qu, _ in self.PALABRAS:
            if es == palabra_es.lower():
                return qu
        return None

    # ── Rule: es_a_ay/2
    def es_a_ay(self, palabra_es: str) -> str | None:
        for es, _, ay in self.PALABRAS:
            if es == palabra_es.lower():
                return ay
        return None

    # ── Rule: qu_a_es/2
    def qu_a_es(self, palabra_qu: str) -> str | None:
        for es, qu, _ in self.PALABRAS:
            if qu == palabra_qu.lower():
                return es
        return None

    # ── Rule: ay_a_es/2
    def ay_a_es(self, palabra_ay: str) -> str | None:
        for es, _, ay in self.PALABRAS:
            if ay == palabra_ay.lower():
                return es
        return None

    # ── Rule: es_saludo/1
    def es_saludo(self, palabra: str) -> bool:
        return any(s == palabra.lower() for s, _ in self.SALUDOS)

    # ── Rule: idioma_del_saludo/2
    def idioma_del_saludo(self, palabra: str) -> str | None:
        for s, idioma in self.SALUDOS:
            if s == palabra.lower():
                return idioma
        return None

    # ── Rule: saludos_de_idioma/2 (mirrors findall)
    def saludos_de_idioma(self, idioma: str) -> list[str]:
        return [s for s, i in self.SALUDOS if i == idioma.lower()]

    # ── Rule: numero_es_a_qu/2
    def numero_es_a_qu(self, num_es: str) -> str | None:
        for es, qu, _ in self.NUMEROS:
            if es == num_es.lower():
                return qu
        return None

    # ── Rule: numero_es_a_ay/2
    def numero_es_a_ay(self, num_es: str) -> str | None:
        for es, _, ay in self.NUMEROS:
            if es == num_es.lower():
                return ay
        return None

    # ── Rule: misma_familia/2
    def misma_familia(self, id1: str, id2: str) -> bool:
        return (
            id1 in self.FAMILIA
            and id2 in self.FAMILIA
            and self.FAMILIA[id1] == self.FAMILIA[id2]
            and id1 != id2
        )

    # ── Rule: traducir_lista/3 (mirrors traducir_lista_qu)
    def traducir_lista(self, palabras: list[str], destino: str) -> list[dict[str, str]]:
        resultados = []
        for p in palabras:
            if destino == "qu":
                trad = self.es_a_qu(p)
            elif destino == "ay":
                trad = self.es_a_ay(p)
            else:
                trad = None
            resultados.append({
                "palabra": p,
                "traduccion": trad or "?",
                "encontrada": trad is not None,
            })
        return resultados

    # ── vocabulario_completo (mirrors findall)
    def vocabulario_completo(self) -> list[dict[str, str]]:
        return [
            {"espanol": es, "quechua": qu, "aimara": ay}
            for es, qu, ay in self.PALABRAS
        ]

    # ── numeros_completos
    def numeros_completos(self) -> list[dict[str, str]]:
        return [
            {"espanol": es, "quechua": qu, "aimara": ay}
            for es, qu, ay in self.NUMEROS
        ]

    # ── Busca una palabra en cualquier idioma y devuelve sus equivalentes
    def buscar_palabra(self, termino: str) -> dict[str, Any] | None:
        t = termino.lower()
        # buscar en español
        for es, qu, ay in self.PALABRAS:
            if es == t:
                return {"espanol": es, "quechua": qu, "aimara": ay, "buscado_en": "espanol"}
        # buscar en quechua
        for es, qu, ay in self.PALABRAS:
            if qu == t:
                return {"espanol": es, "quechua": qu, "aimara": ay, "buscado_en": "quechua"}
        # buscar en aimara
        for es, qu, ay in self.PALABRAS:
            if ay == t:
                return {"espanol": es, "quechua": qu, "aimara": ay, "buscado_en": "aimara"}
        return None


# ── Singletons reutilizados por el router
scala_processor = ScalaProcessor()
prolog_engine   = PrologEngine()
