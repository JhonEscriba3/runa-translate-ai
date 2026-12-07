/**
 * RunaTranslate - Módulo Scala
 * Procesamiento estructurado de traducciones entre Español, Quechua y Aimara.
 *
 * Conceptos demostrados:
 *  - Programación funcional e inmutabilidad
 *  - Programación orientada a objetos (case class, object, trait)
 *  - Pattern Matching
 *  - Funciones de orden superior (map, filter, groupBy)
 *  - Listas e inmutabilidad
 */

// ─────────────────────────────────────────────
// 1. CASE CLASSES — Representación inmutable de datos
// ─────────────────────────────────────────────

/** Representa una solicitud de traducción con sus metadatos. */
case class Traduccion(
  id: Int,
  texto: String,
  idiomaOrigen: String,
  idiomaDestino: String,
  resultado: String,
  modo: String = "texto"
)

/** Representa un par de palabras entre dos idiomas. */
case class ParPalabra(
  palabra: String,
  traduccion: String,
  idiomaOrigen: String,
  idiomaDestino: String
)

/** Resultado del análisis lingüístico de una traducción. */
case class AnalisisLinguistico(
  traduccion: Traduccion,
  nombreOrigen: String,
  nombreDestino: String,
  longitudOriginal: Int,
  longitudTraduccion: Int,
  esTraduccionCorta: Boolean
)

// ─────────────────────────────────────────────
// 2. TRAIT — Contrato para procesadores de idioma
// ─────────────────────────────────────────────

trait ProcesadorIdioma {
  def identificarIdioma(codigo: String): String
  def normalizar(texto: String): String
}

// ─────────────────────────────────────────────
// 3. OBJECT PRINCIPAL — Lógica funcional
// ─────────────────────────────────────────────

object RunaTranslate extends ProcesadorIdioma {

  // ── 3.1 Pattern Matching: identifica el nombre completo del idioma
  def identificarIdioma(codigo: String): String = codigo match {
    case "es" => "Español"
    case "qu" => "Quechua (Runasimi)"
    case "ay" => "Aimara (Aymara)"
    case _    => "Idioma no reconocido"
  }

  // ── 3.2 Pattern Matching: determina la familia lingüística
  def familiaLinguistica(codigo: String): String = codigo match {
    case "es"        => "Lengua Indoeuropea (Románica)"
    case "qu" | "ay" => "Lengua Andina Originaria"
    case _           => "Desconocida"
  }

  // ── 3.3 Función pura: normaliza texto (minúsculas y sin espacios extra)
  def normalizar(texto: String): String =
    texto.trim.toLowerCase.replaceAll("\\s+", " ")

  // ── 3.4 Función pura: analiza una traducción y devuelve su análisis
  def analizarTraduccion(t: Traduccion): AnalisisLinguistico =
    AnalisisLinguistico(
      traduccion       = t,
      nombreOrigen     = identificarIdioma(t.idiomaOrigen),
      nombreDestino    = identificarIdioma(t.idiomaDestino),
      longitudOriginal = t.texto.length,
      longitudTraduccion = t.resultado.length,
      esTraduccionCorta  = t.resultado.length < t.texto.length
    )

  // ── 3.5 Función de orden superior: filtra por idioma de origen
  def filtrarPorOrigen(traducciones: List[Traduccion], origen: String): List[Traduccion] =
    traducciones.filter(_.idiomaOrigen == origen)

  // ── 3.6 Función de orden superior: agrupa por par de idiomas
  def agruparPorPar(traducciones: List[Traduccion]): Map[String, List[Traduccion]] =
    traducciones.groupBy(t => s"${t.idiomaOrigen}_${t.idiomaDestino}")

  // ── 3.7 Función pura: genera un resumen estadístico de una lista
  def resumenEstadistico(traducciones: List[Traduccion]): Map[String, Any] = {
    val grupos = agruparPorPar(traducciones)
    Map(
      "total"            -> traducciones.length,
      "modos"            -> traducciones.groupBy(_.modo).map { case (k, v) => k -> v.length },
      "pares_de_idiomas" -> grupos.map { case (k, v) => k -> v.length }
    )
  }

  // ── 3.8 Inmutabilidad: agrega una traducción a la lista (devuelve nueva lista)
  def agregarTraduccion(lista: List[Traduccion], nueva: Traduccion): List[Traduccion] =
    lista :+ nueva

  // ─────────────────────────────────────────────
  // 4. PROGRAMA PRINCIPAL — Demostración completa
  // ─────────────────────────────────────────────

  def main(args: Array[String]): Unit = {

    println("=" * 60)
    println("  RunaTranslate — Módulo Scala")
    println("  Procesamiento de Traducciones Andinas")
    println("=" * 60)

    // ── 4.1 Crear traducciones (datos inmutables)
    val traducciones: List[Traduccion] = List(
      Traduccion(1, "hola",          "es", "qu", "napaykullayki"),
      Traduccion(2, "buenos días",   "es", "qu", "allin p'unchay"),
      Traduccion(3, "gracias",       "es", "qu", "sulpayki"),
      Traduccion(4, "agua",          "es", "qu", "yaku"),
      Traduccion(5, "hola",          "es", "ay", "kamisaraki"),
      Traduccion(6, "buenos días",   "es", "ay", "aski qañañarakiw"),
      Traduccion(7, "gracias",       "es", "ay", "yuspagara"),
      Traduccion(8, "napaykullayki", "qu", "es", "hola"),
      Traduccion(9, "kamisaraki",    "ay", "es", "hola")
    )

    // ── 4.2 Pattern Matching sobre idiomas
    println("\n[1] IDENTIFICACIÓN DE IDIOMAS (Pattern Matching)")
    println("-" * 45)
    List("es", "qu", "ay", "fr").foreach { codigo =>
      println(s"  Código '$codigo' => ${identificarIdioma(codigo)} | Familia: ${familiaLinguistica(codigo)}")
    }

    // ── 4.3 Función de orden superior: map para analizar todas
    println("\n[2] ANÁLISIS LINGÜÍSTICO (map)")
    println("-" * 45)
    val analisis = traducciones.map(analizarTraduccion)
    analisis.take(3).foreach { a =>
      println(s"  '${a.traduccion.texto}' (${a.nombreOrigen}) → '${a.traduccion.resultado}' (${a.nombreDestino})")
      println(s"    Longitud: ${a.longitudOriginal} → ${a.longitudTraduccion} | ¿Más corta?: ${a.esTraduccionCorta}")
    }

    // ── 4.4 filter: solo traducciones desde Español
    println("\n[3] FILTRADO POR ORIGEN 'es' (filter)")
    println("-" * 45)
    val desdeEspanol = filtrarPorOrigen(traducciones, "es")
    desdeEspanol.foreach(t => println(s"  ${t.texto} → ${t.resultado} [${t.idiomaDestino}]"))

    // ── 4.5 groupBy: agrupar por par de idiomas
    println("\n[4] AGRUPACIÓN POR PAR (groupBy)")
    println("-" * 45)
    val grupos = agruparPorPar(traducciones)
    grupos.foreach { case (par, lista) =>
      println(s"  $par: ${lista.length} traduccion(es)")
    }

    // ── 4.6 Inmutabilidad: agregar sin modificar la lista original
    println("\n[5] INMUTABILIDAD (lista original intacta)")
    println("-" * 45)
    val nuevaTraduccion = Traduccion(10, "agua", "es", "ay", "uma")
    val listaAmpliada   = agregarTraduccion(traducciones, nuevaTraduccion)
    println(s"  Lista original: ${traducciones.length} elementos")
    println(s"  Lista ampliada: ${listaAmpliada.length} elementos")
    println(s"  Nueva entrada : '${nuevaTraduccion.texto}' → '${nuevaTraduccion.resultado}' [${nuevaTraduccion.idiomaDestino}]")

    // ── 4.7 Estadísticas
    println("\n[6] ESTADÍSTICAS GENERALES")
    println("-" * 45)
    val stats = resumenEstadistico(traducciones)
    println(s"  Total de traducciones: ${stats("total")}")
    println(s"  Por par de idiomas   : ${stats("pares_de_idiomas")}")

    // ── 4.8 Normalización de texto
    println("\n[7] NORMALIZACIÓN DE TEXTO")
    println("-" * 45)
    val textos = List("  Hola Mundo  ", "BUENOS DÍAS", "  allin  p'unchay  ")
    textos.foreach(t => println(s"  '${t}' → '${normalizar(t)}'"))

    println("\n" + "=" * 60)
    println("  Módulo Scala ejecutado exitosamente.")
    println("=" * 60)
  }
}
