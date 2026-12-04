
"""Integra la generación de conclusiones y consultas con Google Gemini."""

import os
import time

from dotenv import load_dotenv
from google import genai

from .normalizacion import SALIDA_DIR


load_dotenv()


def elegirModelos(client):
    """Lista modelos Flash disponibles que admiten generación de contenido."""

    nombres = []

    for m in client.models.list():

        if "generateContent" in (m.supported_actions or []):

            n = m.name.replace("models/", "")

            if (
                "flash" in n
                and not any(
                    x in n
                    for x in (
                        "image", "tts", "live", "audio",
                        "embedding", "preview", "omni"
                    )
                )
            ):
                nombres.append(n)

    return sorted(nombres, reverse=True)


def analizarConIA(tablaCorr, dt, nivel):
    """Genera una conclusión en español a partir de correlaciones y datos. """

    prompt = f"""Eres un analista de datos. Analiza estas correlaciones entre pobreza,
ingresos empresariales y matrícula de premedia y media en Panamá
(nivel de análisis: {nivel}).

Para cada par de variables explica en español:

1) Qué tan fuerte es la relación y en qué dirección (positiva o negativa).
2) Interpreta el p-valor: un valor superior a 0.05 indica que no hay
evidencia estadística suficiente para rechazar la hipótesis nula
al nivel del 5%.
3) Considera que existen observaciones repetidas de las mismas
provincias a través de distintos años, por lo que no deben
considerarse completamente independientes.
4) Qué podría estar pasando y qué se podría hacer para mejorar
(sin afirmar causalidad).

Al final, resume en 3 líneas la conclusión general y menciona
las limitaciones.

Correlaciones (pearson, spearman y su p-valor):
{tablaCorr.to_string(index=False)}

Datos usados:
{dt.round(2).to_string(index=False)}
"""

    SALIDA_DIR.mkdir(parents=True, exist_ok=True)

    ruta_prompt = SALIDA_DIR / "prompt.txt"

    with open(ruta_prompt, "w", encoding="utf-8") as f:
        f.write(prompt)

    clave = os.environ.get("GEMINI_API_KEY")

    if not clave:
        print(
            "No hay GEMINI_API_KEY; "
            "el prompt quedó en salida/prompt.txt"
        )
        return None

    try:
        client = genai.Client(api_key=clave)

        # Prioriza los modelos Flash disponibles; se pueden anteponer desde el entorno.
        modelos = elegirModelos(client)

        if os.environ.get("GEMINI_MODEL"):
            modelos.insert(0, os.environ["GEMINI_MODEL"])

        print("Modelos disponibles:", modelos[:5])

        for modelo in modelos:

            # Reintenta hasta tres veces ante errores temporales de disponibilidad.
            for intento in range(3):

                try:
                    r = client.models.generate_content(
                        model=modelo,
                        contents=prompt
                    )

                    print(f"Análisis generado con {modelo}")

                    return r.text

                except Exception as e:

                    msg = str(e)

                    print(
                        f"{modelo} intento {intento + 1} falló "
                        f"({msg[:80]})"
                    )

                    if "503" in msg or "UNAVAILABLE" in msg:
                        time.sleep(5 * (intento + 1))
                        continue

                    break

        print(
            "Ningún modelo respondió; "
            "el prompt quedó en salida/prompt.txt"
        )

        return None

    except Exception as e:

        print(
            f"La API de la IA falló ({e}); "
            "el prompt quedó en salida/prompt.txt"
        )

        return None


def responderConsulta(pregunta, datos, correlaciones):
    """Envía a Gemini una pregunta contextualizada con datos del proyecto."""

    clave = os.environ.get("GEMINI_API_KEY")

    if not clave:
        raise ValueError("No se encontró GEMINI_API_KEY.")

    modelo = os.environ.get(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    cliente = genai.Client(api_key=clave)

    prompt = f"""
Eres un asistente especializado en analizar datos
socioeconómicos de Panamá.

Responde la pregunta del usuario utilizando únicamente
la información proporcionada.

No inventes cifras, provincias ni resultados.
No confundas correlación con causalidad.
Si los datos no permiten responder, indícalo.

DATOS DISPONIBLES:
{datos.to_string(index=False)}

CORRELACIONES GENERALES DEL PROYECTO:
{correlaciones.to_string(index=False)}

IMPORTANTE:
Las correlaciones proporcionadas corresponden al conjunto
general de datos. Los datos de la tabla pueden estar filtrados
por provincia o año.

PREGUNTA DEL USUARIO:
{pregunta}

Responde en español, de manera clara y explicando los datos
que utilizaste.
"""

    respuesta = cliente.models.generate_content(
        model=modelo,
        contents=prompt
    )

    return respuesta.text

