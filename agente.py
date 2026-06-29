import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import GEMINI_API_KEY

# Inicializar Gemini Flash
llm = ChatGoogleGenerativeAI(
    model   = "gemini-2.0-flash",
    api_key = GEMINI_API_KEY
)

def consultar_agente(symbol, precio_actual, sma7, sma25, rsi, retorno, decision_rf):
    """
    Recibe los indicadores técnicos y la decisión del RandomForest
    y le pide a Gemini que valide o corrija la decisión
    """
    contexto = f"""
    Par operado:               {symbol}
    Precio actual:             ${precio_actual:,.2f}
    SMA 7 períodos:            ${sma7:.2f}
    SMA 25 períodos:           ${sma25:.2f}
    RSI actual:                {rsi:.2f}
    Retorno última vela:       {retorno:.4f}%
    Decisión del RandomForest: {"COMPRAR" if decision_rf == 1 else "VENDER"}
    """

    mensajes = [
        SystemMessage(content="""
            Eres un experto en trading de criptomonedas.
            Recibirás indicadores técnicos del mercado y la decisión
            de un modelo RandomForest. Tu tarea es:
            1. Analizar los indicadores
            2. Validar o cuestionar la decisión del modelo
            3. Dar una recomendación final

            Reglas de análisis:
            - RSI > 70: mercado sobrecomprado, considerar vender
            - RSI < 30: mercado sobrevendido, considerar comprar
            - SMA_7 > SMA_25: tendencia alcista, considerar comprar
            - SMA_7 < SMA_25: tendencia bajista, considerar vender

            Responde siempre en español y de forma concisa.
            Termina SIEMPRE con exactamente una de estas dos líneas:
            DECISIÓN FINAL: COMPRAR
            DECISIÓN FINAL: VENDER
        """),
        HumanMessage(content=f"Analiza estos datos del mercado:\n{contexto}")
    ]

    try:
        respuesta = llm.invoke(mensajes)
        return respuesta.content
    except Exception as e:
        mensaje_error = str(e)
        if "429" in mensaje_error or "RESOURCE_EXHAUSTED" in mensaje_error:
            print(f"   ⚠️ Gemini: límite de requests alcanzado, esperando 15 segundos...")
            time.sleep(15)
        else:
            print(f"   ⚠️ Error al consultar Gemini: {e}")
        return None

def extraer_decision(respuesta_agente):
    """Extrae la decisión final del texto del agente"""
    if respuesta_agente is None:
        return None
    if "DECISIÓN FINAL: COMPRAR" in respuesta_agente:
        return 1
    elif "DECISIÓN FINAL: VENDER" in respuesta_agente:
        return 0
    else:
        return None