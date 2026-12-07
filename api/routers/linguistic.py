"""
linguistic.py — Router for linguistic tools endpoints.

Exposes the Scala (structural analysis) and Prolog (rule-based dictionary)
modules via REST endpoints under /api/v1/linguistic-tools.

Endpoints:
  GET  /api/v1/linguistic-tools/languages          → list all languages + metadata
  POST /api/v1/linguistic-tools/analyze            → Scala: analyze a translation
  GET  /api/v1/linguistic-tools/dictionary         → Prolog: full vocabulary
  GET  /api/v1/linguistic-tools/dictionary/search  → Prolog: search a word
  GET  /api/v1/linguistic-tools/numbers            → Prolog: numeric dictionary
  GET  /api/v1/linguistic-tools/greetings          → Prolog: greetings by language
  POST /api/v1/linguistic-tools/translate-list     → Prolog: translate word list
  POST /api/v1/linguistic-tools/check-greeting     → Prolog: check if word is greeting
  GET  /api/v1/linguistic-tools/same-family        → Prolog: check shared language family
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional

from services.linguistic_service import scala_processor, prolog_engine

router = APIRouter(
    prefix="/api/v1/linguistic-tools",
    tags=["Herramientas Lingüísticas (Scala + Prolog)"],
)


# ─────────────────────────────────────────────
# Request / Response models
# ─────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    texto: str
    idioma_origen: str
    idioma_destino: str
    resultado: str


class TranslateListRequest(BaseModel):
    palabras: list[str]
    destino: str  # "qu" or "ay"


class CheckGreetingRequest(BaseModel):
    palabra: str


# ─────────────────────────────────────────────
# SCALA endpoints
# ─────────────────────────────────────────────

@router.get(
    "/languages",
    summary="[Scala] Listar idiomas soportados",
    description="Devuelve los tres idiomas del sistema con su nombre completo y familia lingüística. Usa pattern matching de Scala internamente.",
)
def get_languages():
    """Returns language metadata using Scala's identificar_idioma and familia_linguistica."""
    languages = []
    for codigo in ["es", "qu", "ay"]:
        # Map code to Prolog idioma name for familia lookup
        prolog_name = {"es": "espanol", "qu": "quechua", "ay": "aimara"}[codigo]
        languages.append({
            "codigo": codigo,
            "nombre": scala_processor.identificar_idioma(codigo),
            "familia": scala_processor.familia_linguistica(codigo),
            "pais_uso": prolog_engine.PAIS_USO.get(prolog_name, ""),
        })
    return {
        "success": True,
        "data": {
            "modulo": "Scala — Pattern Matching + Prolog — Hechos",
            "idiomas": languages,
        },
    }


@router.post(
    "/analyze",
    summary="[Scala] Analizar una traducción",
    description=(
        "Recibe un par de texto original y su traducción, y devuelve un análisis "
        "estructurado usando las case classes y funciones de RunaTranslate.scala."
    ),
)
def analyze_translation(req: AnalyzeRequest):
    """Mirrors RunaTranslate.analizarTraduccion() from Scala."""
    valid_langs = {"es", "qu", "ay"}
    if req.idioma_origen not in valid_langs or req.idioma_destino not in valid_langs:
        raise HTTPException(
            status_code=400,
            detail={"success": False, "error": "Código de idioma inválido. Use: es, qu, ay"},
        )
    if req.idioma_origen == req.idioma_destino:
        raise HTTPException(
            status_code=400,
            detail={"success": False, "error": "El idioma de origen y destino no pueden ser el mismo."},
        )

    analysis = scala_processor.analizar_traduccion(
        texto=req.texto,
        idioma_origen=req.idioma_origen,
        idioma_destino=req.idioma_destino,
        resultado=req.resultado,
    )

    return {
        "success": True,
        "data": {
            "modulo": "Scala — case class Traduccion + AnalisisLinguistico",
            "analisis": analysis,
        },
    }


# ─────────────────────────────────────────────
# PROLOG endpoints
# ─────────────────────────────────────────────

@router.get(
    "/dictionary",
    summary="[Prolog] Vocabulario completo",
    description=(
        "Devuelve el diccionario completo de palabras en Español, Quechua y Aimara. "
        "Equivale a la consulta Prolog: vocabulario_completo(L)."
    ),
)
def get_dictionary():
    """Mirrors Prolog vocabulario_completo/1."""
    vocab = prolog_engine.vocabulario_completo()
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Hechos palabra/3 + Regla vocabulario_completo/1",
            "total": len(vocab),
            "vocabulario": vocab,
        },
    }


@router.get(
    "/dictionary/search",
    summary="[Prolog] Buscar palabra",
    description=(
        "Busca una palabra en cualquier idioma y devuelve sus equivalentes. "
        "Equivale a las consultas Prolog: es_a_qu/2, es_a_ay/2, qu_a_es/2, ay_a_es/2."
    ),
)
def search_word(
    q: str = Query(..., description="Palabra a buscar (en cualquier idioma)"),
):
    """Mirrors Prolog buscar_palabra logic using es_a_qu, qu_a_es, ay_a_es rules."""
    result = prolog_engine.buscar_palabra(q)
    if not result:
        raise HTTPException(
            status_code=404,
            detail={
                "success": False,
                "error": f"Palabra '{q}' no encontrada en el diccionario.",
            },
        )
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Reglas es_a_qu/2, es_a_ay/2, qu_a_es/2, ay_a_es/2",
            "resultado": result,
        },
    }


@router.get(
    "/numbers",
    summary="[Prolog] Diccionario numérico (1–10)",
    description=(
        "Devuelve los números del 1 al 10 en los tres idiomas. "
        "Equivale a la consulta Prolog: numero(ES, QU, AY)."
    ),
)
def get_numbers():
    """Mirrors Prolog numero/3 facts."""
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Hechos numero/3",
            "numeros": prolog_engine.numeros_completos(),
        },
    }


@router.get(
    "/greetings",
    summary="[Prolog] Saludos por idioma",
    description=(
        "Devuelve los saludos de un idioma específico. "
        "Equivale a la consulta Prolog: saludos_de_idioma(Idioma, Saludos)."
    ),
)
def get_greetings(
    idioma: str = Query(
        "quechua",
        description="Idioma: espanol, quechua o aimara",
    ),
):
    """Mirrors Prolog saludos_de_idioma/2 using findall."""
    valid = {"espanol", "quechua", "aimara"}
    if idioma.lower() not in valid:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error": f"Idioma inválido. Use: {', '.join(valid)}",
            },
        )
    saludos = prolog_engine.saludos_de_idioma(idioma)
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Hechos saludo/2 + Regla saludos_de_idioma/2",
            "idioma": idioma,
            "saludos": saludos,
            "total": len(saludos),
        },
    }


@router.post(
    "/translate-list",
    summary="[Prolog] Traducir lista de palabras",
    description=(
        "Traduce una lista de palabras del Español a Quechua o Aimara. "
        "Equivale a la regla Prolog: traducir_lista_qu/2 o traducir_lista_ay/2."
    ),
)
def translate_list(req: TranslateListRequest):
    """Mirrors Prolog traducir_lista_qu/2 and traducir_lista_ay/2."""
    if req.destino not in {"qu", "ay"}:
        raise HTTPException(
            status_code=400,
            detail={"success": False, "error": "El destino debe ser 'qu' (Quechua) o 'ay' (Aimara)."},
        )
    if not req.palabras:
        raise HTTPException(
            status_code=400,
            detail={"success": False, "error": "La lista de palabras no puede estar vacía."},
        )

    resultados = prolog_engine.traducir_lista(req.palabras, req.destino)
    nombre_destino = scala_processor.identificar_idioma(req.destino)
    encontradas = sum(1 for r in resultados if r["encontrada"])

    return {
        "success": True,
        "data": {
            "modulo": f"Prolog — Regla traducir_lista_{req.destino}/2",
            "idioma_destino": nombre_destino,
            "total_palabras": len(resultados),
            "encontradas": encontradas,
            "no_encontradas": len(resultados) - encontradas,
            "traducciones": resultados,
        },
    }


@router.post(
    "/check-greeting",
    summary="[Prolog] Verificar si una palabra es un saludo",
    description=(
        "Verifica si una palabra es un saludo válido e indica en qué idioma. "
        "Equivale a las consultas Prolog: es_saludo/1 y idioma_del_saludo/2."
    ),
)
def check_greeting(req: CheckGreetingRequest):
    """Mirrors Prolog es_saludo/1 and idioma_del_saludo/2."""
    es_saludo = prolog_engine.es_saludo(req.palabra)
    idioma = prolog_engine.idioma_del_saludo(req.palabra)
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Reglas es_saludo/1 + idioma_del_saludo/2",
            "palabra": req.palabra,
            "es_saludo": es_saludo,
            "idioma": idioma,
            "nombre_idioma": scala_processor.identificar_idioma(
                {"espanol": "es", "quechua": "qu", "aimara": "ay"}.get(idioma or "", "?")
            ) if idioma else None,
        },
    }


@router.get(
    "/same-family",
    summary="[Prolog] Verificar familia lingüística compartida",
    description=(
        "Verifica si dos idiomas pertenecen a la misma familia lingüística. "
        "Equivale a la regla Prolog: misma_familia/2."
    ),
)
def check_same_family(
    idioma1: str = Query(..., description="Primer idioma: espanol, quechua o aimara"),
    idioma2: str = Query(..., description="Segundo idioma: espanol, quechua o aimara"),
):
    """Mirrors Prolog misma_familia/2."""
    valid = {"espanol", "quechua", "aimara"}
    if idioma1.lower() not in valid or idioma2.lower() not in valid:
        raise HTTPException(
            status_code=400,
            detail={"success": False, "error": f"Idiomas válidos: {', '.join(valid)}"},
        )
    resultado = prolog_engine.misma_familia(idioma1.lower(), idioma2.lower())
    familia1  = prolog_engine.FAMILIA.get(idioma1.lower(), "Desconocida")
    familia2  = prolog_engine.FAMILIA.get(idioma2.lower(), "Desconocida")
    return {
        "success": True,
        "data": {
            "modulo": "Prolog — Regla misma_familia/2",
            "idioma1": {"nombre": idioma1, "familia": familia1},
            "idioma2": {"nombre": idioma2, "familia": familia2},
            "misma_familia": resultado,
        },
    }
