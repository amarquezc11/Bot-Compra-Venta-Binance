from binance.client import Client
import pandas as pd
import time
from config import API_KEY, API_SECRET, SYMBOLS, INTERVALO, CANTIDADES
from model  import preparar_datos, entrenar_modelo
from agente import consultar_agente, extraer_decision
from datetime import datetime

# Importaciones de Firebase
import firebase_admin
from firebase_admin import credentials, firestore

# ── 1. INICIALIZAR ENTORNOS (Binance Testnet & Firebase) ──────────────────
client = Client(API_KEY, API_SECRET, testnet=True)

# Sincronizar tiempo correctamente con Binance
server_time = client.get_server_time()
client.timestamp_offset = server_time['serverTime'] - int(time.time() * 1000)
print(f"⏱️ Tiempo sincronizado. Offset: {client.timestamp_offset}ms")

# Inicializar Firebase Firestore
cred = credentials.Certificate("firebase-credentials.json")
firebase_admin.initialize_app(cred)
db = firestore.client()
print("🔥 Conexión establecida con Firebase Firestore con éxito.")

# ── 2. FUNCIONES DE HISTORIAL DE PRECIOS Y BALANCES ───────────────────────
def obtener_velas(symbol):
    """Descarga el historial de precios de Binance para una moneda"""
    velas = client.get_klines(symbol=symbol, interval=INTERVALO, limit=200)
    df = pd.DataFrame(velas, columns=[
        'time','open','high','low','close','volume',
        'close_time','qav','trades','tbav','tbqv','ignore'
    ])
    df['close'] = df['close'].astype(float)
    return df

def obtener_balance(moneda):
    """Obtiene el balance libre de una moneda específica"""
    try:
        balance = client.get_asset_balance(asset=moneda)
        return float(balance['free']) if balance else 0.0
    except:
        return 0.0

# [Migrado de monitor.py] 
def procesar_y_subir_balance_completo():
    """Calcula el balance completo del Testnet y lo sube a Firestore"""
    try:
        cuenta = client.get_account()
        precios = client.get_all_tickers()
        precios_dict = {p['symbol']: float(p['price']) for p in precios}

        total_usdt = 0
        lista_activos = []

        for activo in cuenta['balances']:
            libre = float(activo['free'])
            bloqueado = float(activo['locked'])

            if libre > 0 or bloqueado > 0:
                simbolo = activo['asset'] + "USDT"
                if activo['asset'] == 'USDT':
                    valor_usdt = libre
                elif simbolo in precios_dict:
                    valor_usdt = libre * precios_dict[simbolo]
                else:
                    valor_usdt = 0

                total_usdt += valor_usdt
                
                lista_activos.append({
                    "asset": activo['asset'],
                    "disponible": libre,
                    "bloqueado": bloqueado,
                    "valor_usdt": valor_usdt
                })

        # Subir el balance general consolidado a Firestore
        db.collection("cuenta").document("balance_general").set({
            "total_usdt": total_usdt,
            "activos": lista_activos,
            "actualizado": datetime.now().isoformat()
        })
        print(f"🏦 [Firebase] Balance general actualizado: ${total_usdt:,.2f} USDT")
    except Exception as e:
        print(f"⚠️ Error al procesar balance para Firebase: {e}")

# [Migrado de monitor.py]
def actualizar_historial_ordenes(symbol):
    """Obtiene las últimas 5 órdenes de Binance y las almacena en Firestore"""
    try:
        ordenes = client.get_all_orders(symbol=symbol, limit=5)
        lista_ordenes_json = []

        for o in ordenes:
            if float(o['executedQty']) > 0:
                precio = float(o['cummulativeQuoteQty']) / float(o['executedQty'])
            else:
                precio = float(o['price'])

            lista_ordenes_json.append({
                "orderId": o['orderId'],
                "status": o['status'],
                "side": o['side'],
                "fecha": datetime.fromtimestamp(o['time'] / 1000).isoformat(),
                "precio": precio,
                "cantidad": float(o['origQty'])
            })

        # Guardar en una subcolección dentro del documento de la moneda
        db.collection("monitoreo").document(symbol).update({
            "ultimas_ordenes": lista_ordenes_json
        })
        print(f"📋 [Firebase] Historial de órdenes actualizado para {symbol}")
    except Exception as e:
        print(f"⚠️ Error al actualizar órdenes en Firebase para {symbol}: {e}")

# ── 3. EJECUCIÓN DE ÓRDENES EN BINANCE ─────────────────────────────────────
def ejecutar_orden(symbol, decision):
    """Envía la orden de compra o venta al Testnet"""
    cantidad = CANTIDADES.get(symbol, 0)
    if cantidad == 0:
        print(f"    ⚠️ No hay cantidad configurada para {symbol} en config.py")
        return

    if decision == 1:
        orden = client.order_market_buy(symbol=symbol, quantity=cantidad)
        print(f"    ✅ COMPRA ejecutada → ID: {orden['orderId']}")
    else:
        orden = client.order_market_sell(symbol=symbol, quantity=cantidad)
        print(f"    ✅ VENTA  ejecutada → ID: {orden['orderId']}")

    time.sleep(1) # Pausa técnica de asentamiento de balance

# ── 4. ANALIZADOR CENTRAL DE MONEDAS ───────────────────────────────────────
def analizar_moneda(symbol):
    print(f"\n  📊 Analizando {symbol}...")

    # 1. Obtener datos
    df = obtener_velas(symbol)

    # 2. Preparar y entrenar modelo
    df_preparado = preparar_datos(df)
    modelo       = entrenar_modelo(df_preparado)

    # 3. Decisión del RandomForest
    caracteristicas = ['SMA_7', 'SMA_25', 'RSI', 'Retorno']
    ultima_vela     = df_preparado[caracteristicas].iloc[-1:]
    decision_rf     = modelo.predict(ultima_vela)[0]
    ultima_fila     = df_preparado.iloc[-1]
    precio_actual   = df['close'].iloc[-1]

    print(f"    🤖 RandomForest dice: {'COMPRAR 🟢' if decision_rf == 1 else 'VENDER 🔴'}")

    # ── GUARDAR DATOS TÉCNICOS DE INMEDIATO EN FIRESTORE ──
    try:
        db.collection("monitoreo").document(symbol).set({
            "precio": float(precio_actual),
            "rsi": float(ultima_fila['RSI']),
            "sma7": float(ultima_fila['SMA_7']),
            "sma25": float(ultima_fila['SMA_25']),
            "rf": int(decision_rf),
            "actualizado": datetime.now().isoformat()
        }, merge=True)
        print(f"    📊 [Firebase] Datos técnicos de {symbol} respaldados.")
    except Exception as e:
        print(f"    ⚠️ Error de guardado técnico en Firestore: {e}")

    # 4. Validar con Gemini
    print(f"    🔮 Consultando Gemini Flash...")
    time.sleep(5)
    
    try:
        respuesta = consultar_agente(
            symbol        = symbol,
            precio_actual = precio_actual,
            sma7          = ultima_fila['SMA_7'],
            sma25         = ultima_fila['SMA_25'],
            rsi           = ultima_fila['RSI'],
            retorno       = ultima_fila['Retorno'],
            decision_rf   = decision_rf
        )
    except Exception as e:
        print(f"    ⚠️ Error al invocar Langchain/Gemini: {e}")
        respuesta = None

    if respuesta is None:
        print("    ⚠️ Sin respuesta de Gemini, usando decisión del RandomForest")
        decision_final = decision_rf
        texto_razonamiento = "Gemini se encuentra temporalmente fuera de servicio o en límite de cuota. Operando bajo el modelo matemático RandomForest."
    else:
        decision_final = extraer_decision(respuesta)
        if decision_final is None:
            decision_final = decision_rf
        texto_razonamiento = respuesta

    # ── [MIGRACIÓN CLAVE] GUARDAR ANÁLISIS, INDICADORES Y SEÑALES EN FIRESTORE ──
    try:
        db.collection("monitoreo").document(symbol).set({
            "gemini": int(decision_final),
            "razonamiento": texto_razonamiento,
            "actualizado": datetime.now().isoformat()
        }, merge=True)
    except Exception as e:
        print(f"    ⚠️ Error al guardar veredicto de IA en Firestore: {e}")

    # 6. Ejecutar orden en Binance
    ejecutar_orden(symbol, decision_final)
    
    # 7. Actualizar el historial de órdenes inmediatamente después de operar
    actualizar_historial_ordenes(symbol)

# ── CICLO PRINCIPAL ────────────────────────────────────────────────────────
print("🤖 Bot iniciado - conectado al Testnet de Binance")
print(f"💱 Monedas configuradas: {', '.join(SYMBOLS)}")

while True:
    try:
        print(f"\n{'═'*50}")
        print(f"🔄 Nuevo ciclo → {datetime.now().strftime('%d/%m/%Y %I:%M:%S %p')}")
        print(f"{'═'*50}")

        # Re-sincronizar tiempo con el servidor
        server_time = client.get_server_time()
        client.timestamp_offset = server_time['serverTime'] - int(time.time() * 1000)

        # 1. Procesar y enviar el balance general de la cuenta global
        procesar_y_subir_balance_completo()

        # 2. Analizar e iterar sobre cada moneda configurada
        for symbol in SYMBOLS:
            try:
                analizar_moneda(symbol)
                time.sleep(2)  # Pausa de cortesía entre monedas
            except Exception as e:
                print(f"    ⚠️ Error con {symbol}: {e}")
                continue

        print(f"\n⏳ Ciclo completo. Esperando 3 minutos (180s) para cuidar límites de la IA...")
        print(f"{'─'*50}")
        time.sleep(180)

    except Exception as e:
        print(f"❌ Error general en el bucle principal: {e}")
        time.sleep(30)