from binance.client import Client
import pandas as pd
import time
from datetime import datetime
from config import API_KEY, API_SECRET, SYMBOLS, GEMINI_API_KEY
from agente import consultar_agente, extraer_decision
from model  import preparar_datos, entrenar_modelo

# Conectar al Testnet
client = Client(API_KEY, API_SECRET, testnet=True)

# Sincronizar tiempo
server_time = client.get_server_time()
client.timestamp_offset = server_time['serverTime'] - int(time.time() * 1000)
print(f"⏱️ Tiempo sincronizado. Offset: {client.timestamp_offset}ms")

# ── Registro de concordancias ────────────────────
historial_concordancias = {}
for symbol in SYMBOLS:
    historial_concordancias[symbol] = {"coinciden": 0, "difieren": 0}

def formato_fecha(timestamp_ms):
    dt = datetime.fromtimestamp(timestamp_ms / 1000)
    return dt.strftime("%d/%m/%Y %I:%M:%S %p")

def ahora():
    return datetime.now().strftime("%d/%m/%Y %I:%M:%S %p")

# ── Balance completo ─────────────────────────────
def ver_balance_completo():
    cuenta  = client.get_account()
    precios = client.get_all_tickers()

    precios_dict = {p['symbol']: float(p['price']) for p in precios}

    print("\n" + "═"*50)
    print("          💼 BALANCE COMPLETO DEL TESTNET")
    print(f"          🕐 {ahora()}")
    print("═"*50)

    total_usdt = 0

    for activo in cuenta['balances']:
        libre     = float(activo['free'])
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

            print(f"\n  {activo['asset']}")
            print(f"  ├ Disponible: {libre:.6f}")
            print(f"  ├ Bloqueado:  {bloqueado:.6f}")
            print(f"  └ Valor USDT: ${valor_usdt:,.2f}")

    print("\n" + "─"*50)
    print(f"  💵 TOTAL ESTIMADO: ${total_usdt:,.2f} USDT")
    print("═"*50)

# ── Precio actual ────────────────────────────────
def ver_precio(symbol):
    precio = client.get_symbol_ticker(symbol=symbol)
    print(f"\n📈 PRECIO ACTUAL {symbol}: {precio['price']} USDT")
    print(f"   🕐 {ahora()}")

# ── Historial de órdenes ─────────────────────────
def ver_ordenes(symbol):
    ordenes = client.get_all_orders(symbol=symbol, limit=5)
    print(f"\n📋 ÚLTIMAS ÓRDENES ({symbol}):")

    if not ordenes:
        print("   No hay órdenes aún")
        return

    for o in ordenes:
        estado = "✅" if o['status'] == 'FILLED' else "⏳"
        tipo   = "🟢 COMPRA" if o['side'] == 'BUY' else "🔴 VENTA"
        fecha  = formato_fecha(o['time'])

        if float(o['executedQty']) > 0:
            precio = float(o['cummulativeQuoteQty']) / float(o['executedQty'])
        else:
            precio = float(o['price'])

        moneda_base = symbol.replace("USDT", "")

        print(f"   {estado} {tipo}")
        print(f"      📅 {fecha}")
        print(f"      💲 Precio:   {precio:.2f} USDT")
        print(f"      📦 Cantidad: {o['origQty']} {moneda_base}")
        print()

# ── Análisis de concordancia IA ──────────────────
def ver_concordancia_ia(symbol):
    """
    Obtiene los datos actuales del mercado, consulta ambas IAs
    y muestra si están de acuerdo o no
    """
    print(f"\n🤖 ANÁLISIS DE IAs ({symbol}):")

    try:
        # Obtener velas y entrenar modelo
        from bot import obtener_velas
        df           = obtener_velas(symbol)
        df_preparado = preparar_datos(df)
        modelo       = entrenar_modelo(df_preparado)

        # Decisión RandomForest
        caracteristicas = ['SMA_7', 'SMA_25', 'RSI', 'Retorno']
        ultima_vela     = df_preparado[caracteristicas].iloc[-1:]
        decision_rf     = modelo.predict(ultima_vela)[0]
        ultima_fila     = df_preparado.iloc[-1]
        precio_actual   = df['close'].iloc[-1]

        rf_texto = "COMPRAR 🟢" if decision_rf == 1 else "VENDER 🔴"
        print(f"   🌲 RandomForest:  {rf_texto}")

        # Decisión Gemini
        print(f"   🔮 Consultando Gemini Flash...")
        respuesta = consultar_agente(
            symbol        = symbol,
            precio_actual = precio_actual,
            sma7          = ultima_fila['SMA_7'],
            sma25         = ultima_fila['SMA_25'],
            rsi           = ultima_fila['RSI'],
            retorno       = ultima_fila['Retorno'],
            decision_rf   = decision_rf
        )

        if respuesta is None:
            print("   ⚠️ Gemini no respondió")
            return

        decision_gemini = extraer_decision(respuesta)

        if decision_gemini is None:
            print("   ⚠️ No se pudo extraer decisión de Gemini")
            return

        gemini_texto = "COMPRAR 🟢" if decision_gemini == 1 else "VENDER 🔴"
        print(f"   🔮 Gemini Flash:  {gemini_texto}")

        # Mostrar análisis completo de Gemini
        print(f"\n   💬 Razonamiento de Gemini:")
        for linea in respuesta.split('\n'):
            if linea.strip():
                print(f"      {linea}")

        # Concordancia
        print()
        if decision_rf == decision_gemini:
            print(f"   ✅ AMBAS IAs COINCIDEN → {gemini_texto}")
            historial_concordancias[symbol]["coinciden"] += 1
        else:
            print(f"   🔄 LAS IAs DIFIEREN")
            print(f"      RandomForest prefiere: {rf_texto}")
            print(f"      Gemini prefiere:       {gemini_texto}")
            historial_concordancias[symbol]["difieren"] += 1

        # Mostrar estadísticas acumuladas
        total     = historial_concordancias[symbol]["coinciden"] + historial_concordancias[symbol]["difieren"]
        coinciden = historial_concordancias[symbol]["coinciden"]

        if total > 0:
            porcentaje = (coinciden / total) * 100
            print(f"\n   📊 Estadísticas de concordancia ({symbol}):")
            print(f"      Coinciden: {coinciden}/{total} veces ({porcentaje:.1f}%)")
            print(f"      Difieren:  {historial_concordancias[symbol]['difieren']}/{total} veces ({100-porcentaje:.1f}%)")

    except Exception as e:
        print(f"   ⚠️ Error en análisis: {e}")

# ── CICLO PRINCIPAL ──────────────────────────────
print("🖥️  Monitor iniciado - conectado al Testnet de Binance")

while True:
    try:
        # Re-sincronizar tiempo
        server_time = client.get_server_time()
        client.timestamp_offset = server_time['serverTime'] - int(time.time() * 1000)

        # Balance general
        ver_balance_completo()

        # Info por moneda
        for symbol in SYMBOLS:
            print("\n" + "─"*50)
            ver_precio(symbol)
            ver_ordenes(symbol)
            ver_concordancia_ia(symbol)

        print("\n" + "═"*50)
        print(f"⏳ Actualizando en 60 segundos...")
        print("═"*50)
        time.sleep(60)

    except Exception as e:
        print(f"❌ Error: {e}")
        time.sleep(30)