import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.utils import resample

def preparar_datos(df):
    df['SMA_7']   = df['close'].rolling(7).mean()
    df['SMA_25']  = df['close'].rolling(25).mean()
    df['RSI']     = calcular_rsi(df['close'])
    df['Retorno'] = df['close'].pct_change()
    df['Target']  = (df['close'].shift(-1) > df['close']).astype(int)
    return df.dropna()

def calcular_rsi(precios, periodo=14):
    delta    = precios.diff()
    ganancia = delta.clip(lower=0).rolling(periodo).mean()
    perdida  = (-delta.clip(upper=0)).rolling(periodo).mean()
    rs       = ganancia / perdida
    return 100 - (100 / (1 + rs))

def balancear_datos(df):
    caracteristicas = ['SMA_7', 'SMA_25', 'RSI', 'Retorno', 'Target']
    df_modelo = df[caracteristicas]

    compras = df_modelo[df_modelo['Target'] == 1]
    ventas  = df_modelo[df_modelo['Target'] == 0]

    minimo      = min(len(compras), len(ventas))
    compras_bal = resample(compras, n_samples=minimo, random_state=42)
    ventas_bal  = resample(ventas,  n_samples=minimo, random_state=42)

    return pd.concat([compras_bal, ventas_bal])

def entrenar_modelo(df):
    df_balanceado   = balancear_datos(df)
    caracteristicas = ['SMA_7', 'SMA_25', 'RSI', 'Retorno']

    X = df_balanceado[caracteristicas]
    y = df_balanceado['Target']

    modelo = RandomForestClassifier(n_estimators=100, random_state=42)
    modelo.fit(X, y)

    print("✅ Modelo entrenado correctamente")
    return modelo