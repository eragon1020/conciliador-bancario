import pandas as pd

from .base import Movimiento, limpiar_valor, normalizar_fecha, requerir_columnas


def parsear_bancolombia(archivo, nombre_banco: str = "Bancolombia") -> list[Movimiento]:
    """
    Parser para extractos de Bancolombia.
    Formato: NRO CTA | TRF1 | FECHA | VALOR | TRF2 | CONCEPTO
    El valor es positivo para creditos y negativo para debitos.
    """
    df = pd.read_excel(archivo, engine="openpyxl")
    df.columns = [str(col).strip().lower() for col in df.columns]

    df = df.rename(columns={
        "fecha": "fecha",
        "valor": "valor",
        "descripcion": "descripcion",
        "trefc": "referencia",
    })

    requerir_columnas(df, ["fecha", "valor"], "Bancolombia")

    movimientos = []
    for _, fila in df.iterrows():
        fecha = normalizar_fecha(fila.get("fecha"))
        if fecha is None:
            continue

        valor_raw = limpiar_valor(fila.get("valor", 0))
        if valor_raw == 0:
            continue

        # El signo original define la naturaleza antes de normalizar a positivo.
        valor_original = fila.get("valor", 0)
        if isinstance(valor_original, (int, float)):
            es_credito = float(valor_original) > 0
        else:
            es_credito = "-" not in str(valor_original)

        movimientos.append(Movimiento(
            fecha=fecha,
            valor=valor_raw,
            naturaleza="C" if es_credito else "D",
            descripcion=str(fila.get("descripcion", "") or ""),
            referencia=str(fila.get("referencia", "") or ""),
            banco=nombre_banco,
            fuente="banco",
        ))

    return movimientos
