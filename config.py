API_KEY    = "BINANCE_API_KEY"
API_SECRET = "BINANCE_SECRET_KEY"

# Parámetros del bot
SYMBOLS = [
    "BTCUSDT",
    "ETHUSDT",
    "BNBUSDT",
#    "XRPUSDT",
#    "DOGEUSDT",      # Dogecoin
#    "ADAUSDT",       # Cardano
#    "MATICUSDT",     # Polygon
]
INTERVALO  = "1m"        # Velas de 1 hora

# Cantidades específicas para cada moneda para cumplir con el mínimo de Binance (~10 USDT)
CANTIDADES = {
    "BTCUSDT": 0.0002,   # ~12 USDT a $60k
    "ETHUSDT": 0.004,    # ~12 USDT a $3k
    "BNBUSDT": 0.02,     # ~12 USDT a $600
    "XRPUSDT": 25.0,     # ~12 USDT a $0.50
    "DOGEUSDT": 80.0,    # ~12 USDT a $0.15
    "ADAUSDT": 25.0,     # ~12 USDT a $0.50
    "MATICUSDT": 15.0    # ~12 USDT a $0.80
}

GEMINI_API_KEY = "[GOOGLE_API_KEY]"