# Reglas y Arquitectura del Proyecto: RunaTranslate

Este archivo define las directrices del proyecto, la arquitectura de referencia, la estructura de base de datos y la hoja de ruta para el desarrollo de **RunaTranslate** (Traductor Inteligente de Lenguas Regionales). Sirve como la "fuente de verdad" para cualquier asistente de IA.

---

## 1. Directrices Generales de Código

- **Idioma de desarrollo**: Código y comentarios en inglés (estándar de la industria), pero documentación y mensajes de usuario final en español.
- **Backend (Python / FastAPI)**:
  - Usar tipado estricto (`Pydantic` v2, `typing`).
  - Formato de respuesta JSON consistente: `{ "success": true/false, "data": ..., "error": ... }`.
  - Estructuración modular: `routers/`, `services/`, `models/`, `core/`.
- **Frontend (React Web - Prioritario)**:
  - Usar TypeScript para tipado estricto.
  - Componentes funcionales con React Hooks (usando Vite para React Web).
  - Diseño responsivo y premium adaptado a dispositivos móviles.
  - Gestión de estado limpia (Context API o Zustand).
  - *Nota*: El desarrollo de la App Móvil (React Native/Expo) queda pospuesto hasta finalizar el frontend web.
- **Control de Cambios**:
  - No romper compatibilidad de APIs existentes sin actualizar la documentación de endpoints aquí descrita.
  - Si se realizan cambios en la estructura de archivos, nombres de carpetas o arquitectura del proyecto, se deben actualizar inmediatamente las representaciones del árbol de directorios tanto en este archivo (AGENTS.md) como en el README.md para mantener la coherencia.

---

## 2. Estructura del Proyecto (Monorepo)

```text
runa-translate-ai/
├── AGENTS.md                # Este archivo de reglas
├── package.json             # Atajos de ejecución del monorepo
├── api/                     # Backend en Python (FastAPI)
│   ├── main.py              # Punto de entrada
│   ├── core/                # Configuración, seguridad y conexión a DB
│   ├── models/              # Modelos de Pydantic y esquemas de MongoDB
│   ├── routers/             # Endpoints (auth, translation, history, linguistic)
│   ├── services/            # Lógica de traducción e IA (NLLB, Gemini, Scala mirror, Prolog mirror)
│   └── requirements.txt     # Dependencias de Python
├── scala/                   # Módulo Scala — Procesamiento estructurado
│   ├── build.sbt            # Configuración del proyecto Scala (sbt)
│   └── src/main/scala/
│       └── RunaTranslate.scala  # Case classes, Pattern Matching, funciones funcionales
├── prolog/                  # Módulo Prolog — Reglas lingüísticas
│   └── runatranslate.pl     # Hechos, reglas, diccionario y consultas
└── web/                     # Frontend Web (React + TypeScript con Vite)
    ├── index.html           # Entrada de la web
    ├── src/
    │   ├── components/      # Componentes reutilizables de UI (Premium UI)
    │   ├── pages/           # Páginas/Pantallas (Traducción, Historial, Estadísticas, Login)
    │   ├── services/        # Clientes de API (fetch a FastAPI, Firebase Auth)
    │   └── hooks/           # Custom hooks
    └── package.json
```

---

## 3. Modelo de Datos (MongoDB)

### Colección: `users`
```json
{
  "_id": "ObjectId",
  "uid": "String (Firebase Auth UID)",
  "email": "String",
  "name": "String",
  "role": "String (user / admin)",
  "createdAt": "ISODate"
}
```

### Colección: `translations`
```json
{
  "_id": "ObjectId",
  "userId": "String (Firebase UID o null si es invitado)",
  "sourceText": "String",
  "translatedText": "String",
  "sourceLanguage": "String (es / qu / ay)",
  "targetLanguage": "String (es / qu / ay)",
  "mode": "String (text / voice)",
  "timestamp": "ISODate"
}
```

### Colección: `statistics` (Agregados para Admin)
```json
{
  "_id": "ObjectId",
  "date": "String (YYYY-MM-DD)",
  "totalTranslations": "Number",
  "languages": {
    "es_qu": "Number",
    "qu_es": "Number",
    "es_ay": "Number",
    "ay_es": "Number"
  },
  "modes": {
    "text": "Number",
    "voice": "Number"
  }
}
```

---

## 4. Diseño de API (FastAPI)

Todos los endpoints deben estar bajo el prefijo `/api/v1`.

### Autenticación (Opcional - Pospuesto / Simplificado)
- *Nota*: Por ahora se priorizará el flujo sin autenticación (usuarios invitados/anónimos).
- `POST /api/v1/auth/register` (Pospuesto): Registrar/sincronizar usuario.
- `POST /api/v1/auth/login` (Pospuesto): Validar token e iniciar sesión.

### Traducción (Motor IA)
- `POST /api/v1/translate`:
  - **Body**: `{ "text": "...", "source_lang": "es/qu/ay", "target_lang": "es/qu/ay" }`
  - **Response**: `{ "translated_text": "...", "context_corrected": true/false }`

### Voz (ASR & TTS)
- `POST /api/v1/voice/asr`:
  - **Body**: Multipart form (archivo de audio) + `source_lang`.
  - **Response**: `{ "text": "..." }`
- `POST /api/v1/voice/tts`:
  - **Body**: `{ "text": "...", "lang": "es/qu/ay" }`
  - **Response**: Archivo de audio (MP3/WAV) o URL temporal del audio generado.

### Historial y Estadísticas (Admin / Usuario)
- `GET /api/v1/history`: Obtener historial de traducciones del usuario autenticado.
- `GET /api/v1/admin/stats`: Obtener métricas agregadas (solo administradores).

### Herramientas Lingüísticas — Scala + Prolog
- `GET  /api/v1/linguistic-tools/languages`: Lista idiomas con nombre y familia (Scala pattern matching).
- `POST /api/v1/linguistic-tools/analyze`: Analiza una traducción con case classes de Scala.
- `GET  /api/v1/linguistic-tools/dictionary`: Vocabulario completo ES/QU/AY (Prolog hechos).
- `GET  /api/v1/linguistic-tools/dictionary/search?q=palabra`: Busca en el diccionario (Prolog reglas).
- `GET  /api/v1/linguistic-tools/numbers`: Diccionario numérico 1–10 (Prolog hechos).
- `GET  /api/v1/linguistic-tools/greetings?idioma=quechua`: Saludos por idioma (Prolog findall).
- `POST /api/v1/linguistic-tools/translate-list`: Traduce lista de palabras (Prolog lista recursiva).
- `POST /api/v1/linguistic-tools/check-greeting`: Verifica si una palabra es saludo (Prolog reglas).
- `GET  /api/v1/linguistic-tools/same-family?idioma1=quechua&idioma2=aimara`: Comparte familia lingüística (Prolog misma_familia/2).

---

## 5. Estrategia de IA

Dado el alcance del proyecto, el desarrollo de modelos de traducción desde cero es complejo. Se aplicará una estrategia de IA 100% gratuita y alineada con los requerimientos del PDF:

1. **Traducción de Texto (Español <-> Quechua / Aimara)**:
   - **Motor Principal**: API de **Google Gemini** (`gemini-2.5-flash-lite`) cuando hay `GEMINI_API_KEY` configurada — traducciones de alta calidad con contexto lingüístico andino.
   - **Motor de Respaldo (Local)**: Modelo **Meta NLLB-200** (`facebook/nllb-200-distilled-600M`) cargado localmente con `transformers` y `torch`. 100% offline, sin tokens de API.
2. **Reconocimiento de Voz (ASR)**:
   - **Web Speech API** nativa del navegador para transcripción de voz a texto.
3. **Síntesis de Voz (TTS)**:
   - **Web Speech API** nativa del navegador para síntesis de voz local y 100% gratuita.

---

## 6. Módulos de Procesamiento Lingüístico

### Módulo Scala (`scala/`)
Implementa el procesamiento estructurado de traducciones usando conceptos de programación funcional y orientada a objetos:
- **Case Classes**: `Traduccion`, `ParPalabra`, `AnalisisLinguistico`
- **Trait**: `ProcesadorIdioma`
- **Pattern Matching**: identificación de idiomas y familias lingüísticas
- **Funciones de orden superior**: `map`, `filter`, `groupBy`
- **Inmutabilidad**: listas y datos no mutables
- **Ejecutar**: `cd scala && sbt run`

### Módulo Prolog (`prolog/`)
Implementa un sistema de reglas lingüísticas y base de conocimiento:
- **Hechos**: idiomas, saludos (18 expresiones), números 1–10, vocabulario (26 palabras)
- **Reglas**: `traduccion_posible/2`, `es_a_qu/2`, `qu_a_es/2`, `misma_familia/2`, `traducir_lista_qu/2`
- **Recursión y listas**: `traducir_lista_qu/2`, `contar_palabras/2`, `findall/3`
- **Ejecutar**: `cd prolog && swipl -s runatranslate.pl`

Ambos módulos están integrados a FastAPI a través de `api/services/linguistic_service.py` (mirrors Python) y expuestos en `GET|POST /api/v1/linguistic-tools/*`.


