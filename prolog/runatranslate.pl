% ============================================================
%  RunaTranslate — Módulo Prolog
%  Sistema de Reglas Lingüísticas: Español, Quechua y Aimara
%
%  Conceptos demostrados:
%   - Hechos (facts)
%   - Reglas (rules)
%   - Consultas (queries)
%   - Recursión
%   - Listas
%   - Unificación y backtracking
% ============================================================


% ─────────────────────────────────────────────
% 1. HECHOS — Idiomas reconocidos
% ─────────────────────────────────────────────

idioma(espanol).
idioma(quechua).
idioma(aimara).

% Nombre completo de cada código de idioma
nombre_idioma(es, "Español").
nombre_idioma(qu, "Quechua (Runasimi)").
nombre_idioma(ay, "Aimara (Aymara)").

% Familia lingüística
familia(espanol, "Indoeuropea - Románica").
familia(quechua, "Andina Originaria").
familia(aimara,  "Andina Originaria").

% País de uso principal
pais_uso(espanol, "Perú, Bolivia, Argentina, México, España").
pais_uso(quechua, "Perú, Bolivia, Ecuador").
pais_uso(aimara,  "Perú, Bolivia, Chile").


% ─────────────────────────────────────────────
% 2. HECHOS — Saludos y expresiones básicas
%    formato: saludo(Palabra, Idioma)
% ─────────────────────────────────────────────

saludo("hola",              espanol).
saludo("buenos días",       espanol).
saludo("buenas tardes",     espanol).
saludo("buenas noches",     espanol).
saludo("¿cómo estás?",      espanol).
saludo("adiós",             espanol).

saludo("napaykullayki",     quechua).
saludo("allin p'unchay",    quechua).
saludo("allin chisi",       quechua).
saludo("allin tuta",        quechua).
saludo("imaynallan kashanki", quechua).
saludo("ripuykichis",       quechua).

saludo("kamisaraki",        aimara).
saludo("aski qañañarakiw",  aimara).
saludo("aski aruraqarakiw", aimara).
saludo("aski arumankiw",    aimara).
saludo("kamistatasa",       aimara).
saludo("ikisiñkamaw",       aimara).


% ─────────────────────────────────────────────
% 3. HECHOS — Diccionario numérico (1–10)
%    formato: numero(Espanol, Quechua, Aimara)
% ─────────────────────────────────────────────

numero("uno",    "huk",    "maya").
numero("dos",    "iskay",  "paya").
numero("tres",   "kimsa",  "kimsa").
numero("cuatro", "tawa",   "pusi").
numero("cinco",  "pichqa", "phisqa").
numero("seis",   "suqta",  "suxta").
numero("siete",  "qanchis","paqallqu").
numero("ocho",   "pusaq",  "kimsaqallqu").
numero("nueve",  "isqun",  "llätunka").
numero("diez",   "chunka", "tunka").


% ─────────────────────────────────────────────
% 4. HECHOS — Diccionario general (vocabulario)
%    formato: palabra(Espanol, Quechua, Aimara)
% ─────────────────────────────────────────────

% Naturaleza
palabra("agua",    "yaku",    "uma").
palabra("fuego",   "nina",    "nina").
palabra("tierra",  "allpa",   "aka pacha").
palabra("sol",     "inti",    "inti").
palabra("luna",    "killa",   "phaxsi").
palabra("estrella","quyllur",  "warawara").
palabra("montaña", "orqo",    "qullo").
palabra("río",     "mayu",    "jawira").
palabra("árbol",   "sach'a",  "quqa").
palabra("flor",    "tika",    "laphaki").

% Personas y familia
palabra("persona", "runa",    "jaqi").
palabra("madre",   "mama",    "tayka").
palabra("padre",   "tayta",   "awki").
palabra("hijo",    "wawa",    "yuqalla").
palabra("hermano", "wawqi",   "kullaka").
palabra("abuelo",  "awki",    "achachi").

% Verbos básicos
palabra("hablar",  "rimanay", "arsuña").
palabra("comer",   "mikhuy",  "manq'aña").
palabra("caminar", "puriy",   "sarañ").
palabra("vivir",   "kawsay",  "jaqiña").
palabra("amar",    "munay",   "munaña").

% Colores
palabra("blanco",  "yuraq",   "janq'u").
palabra("negro",   "yana",    "ch'iyara").
palabra("rojo",    "puka",    "wila").
palabra("verde",   "q'umir",  "ch'uxña").
palabra("amarillo","q'illu",  "q'illu").


% ─────────────────────────────────────────────
% 5. REGLAS — Lógica lingüística
% ─────────────────────────────────────────────

% Regla: verifica si dos idiomas son distintos (traducción posible)
traduccion_posible(Origen, Destino) :-
    idioma(Origen),
    idioma(Destino),
    Origen \= Destino.

% Regla: obtiene el equivalente en Quechua de una palabra en Español
es_a_qu(PalabraES, PalabraQU) :-
    palabra(PalabraES, PalabraQU, _).

% Regla: obtiene el equivalente en Aimara de una palabra en Español
es_a_ay(PalabraES, PalabraAY) :-
    palabra(PalabraES, _, PalabraAY).

% Regla: obtiene el equivalente en Español de una palabra en Quechua
qu_a_es(PalabraQU, PalabraES) :-
    palabra(PalabraES, PalabraQU, _).

% Regla: obtiene el equivalente en Español de una palabra en Aimara
ay_a_es(PalabraAY, PalabraES) :-
    palabra(PalabraES, _, PalabraAY).

% Regla: verifica si una palabra es un saludo válido en algún idioma
es_saludo(Palabra) :-
    saludo(Palabra, _).

% Regla: identifica en qué idioma está un saludo
idioma_del_saludo(Palabra, Idioma) :-
    saludo(Palabra, Idioma).

% Regla: traduce un número del Español al Quechua
numero_es_a_qu(NumES, NumQU) :-
    numero(NumES, NumQU, _).

% Regla: traduce un número del Español al Aimara
numero_es_a_ay(NumES, NumAY) :-
    numero(NumES, _, NumAY).

% Regla: verifica si dos idiomas pertenecen a la misma familia
misma_familia(Id1, Id2) :-
    familia(Id1, Fam),
    familia(Id2, Fam),
    Id1 \= Id2.

% Regla recursiva: cuenta palabras en el diccionario para un idioma
% (auxiliar interno — recorre la lista de pares)
contar_palabras([], 0).
contar_palabras([_|Resto], N) :-
    contar_palabras(Resto, N1),
    N is N1 + 1.

% Regla: obtiene todos los saludos de un idioma dado
saludos_de_idioma(Idioma, Saludos) :-
    findall(S, saludo(S, Idioma), Saludos).

% Regla: obtiene todo el vocabulario disponible como lista
vocabulario_completo(Lista) :-
    findall(es(ES)-qu(QU)-ay(AY), palabra(ES, QU, AY), Lista).

% Regla: traduce una lista de palabras de Español a Quechua
traducir_lista_qu([], []).
traducir_lista_qu([H|T], [TH|TT]) :-
    ( es_a_qu(H, TH) -> true ; TH = "?" ),
    traducir_lista_qu(T, TT).

% Regla: traduce una lista de palabras de Español a Aimara
traducir_lista_ay([], []).
traducir_lista_ay([H|T], [TH|TT]) :-
    ( es_a_ay(H, TH) -> true ; TH = "?" ),
    traducir_lista_ay(T, TT).


% ─────────────────────────────────────────────
% 6. CONSULTAS DE DEMOSTRACIÓN
%    Para ejecutar: swipl -s runatranslate.pl
%    Luego escribe las consultas en el prompt ?-
% ─────────────────────────────────────────────

/*
  CONSULTAS DE EJEMPLO:

  % ¿Cuántos idiomas están registrados?
  ?- findall(X, idioma(X), L), length(L, N).
  % N = 3.

  % ¿Cuáles son todos los saludos en Quechua?
  ?- saludos_de_idioma(quechua, S).
  % S = ["napaykullayki", "allin p'unchay", ...]

  % ¿Cómo se dice "agua" en Quechua?
  ?- es_a_qu("agua", X).
  % X = "yaku".

  % ¿Cómo se dice "agua" en Aimara?
  ?- es_a_ay("agua", X).
  % X = "uma".

  % ¿Cómo se dice "yaku" en Español?
  ?- qu_a_es("yaku", X).
  % X = "agua".

  % ¿Cómo se dice "tres" en Quechua y Aimara?
  ?- numero("tres", Q, A).
  % Q = "kimsa", A = "kimsa".

  % ¿Es "kamisaraki" un saludo?
  ?- es_saludo("kamisaraki").
  % true.

  % ¿En qué idioma está "napaykullayki"?
  ?- idioma_del_saludo("napaykullayki", Idioma).
  % Idioma = quechua.

  % ¿Son Quechua y Aimara de la misma familia?
  ?- misma_familia(quechua, aimara).
  % true.

  % ¿Es posible traducir de Quechua a Aimara?
  ?- traduccion_posible(quechua, aimara).
  % true.

  % Traducir lista de palabras ES → QU
  ?- traducir_lista_qu(["agua", "sol", "luna"], T).
  % T = ["yaku", "inti", "killa"].

  % Vocabulario completo
  ?- vocabulario_completo(L), length(L, N).
  % N = 25.
*/
