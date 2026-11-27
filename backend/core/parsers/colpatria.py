import pandas as pd

from .base import Movimiento, limpiar_valor, normalizar_fecha, requerir_columnas


def parsear_colpatria(archivo, nombre_banco: str = "Colpatria") -> list[Movimiento]:
    """
    Parser para extractos de Colpatria.
    Formato: ID Movimiento | Naturaleza | Nit | Tipo Cuenta | No Cuenta |
             Fecha | Oficina | Descripcion | Valor Debito | Valor Credito
    """
    df = pd.read_excel(archivo, engine="openpyxl")
    df.columns = [str(col).strip() for col in df.columns]

    df = df.rename(columns={
        "Fecha": "fecha",
        "Descripción": "descripcion",
        "Descripcion": "descripcion",
        "Valor Débito": "debito",
        "Valor Debito": "debito",
        "Valor Crédito": "credito",
        "Valor Credito": "credito",
        "ID Movimiento": "referencia",
    })

    requerir_columnas(df, ["fecha"], "Colpatria")
    if "debito" not in df.columns and "credito" not in df.columns:
        raise ValueError(
            "El archivo de Colpatria no contiene columnas de débitos ni créditos. "
            f"Columnas encontradas: {list(df.columns)}"
        )

    movimientos = []
    for _, fila in df.iterrows():
        fecha = normalizar_fecha(fila.get("fecha"))
        if fecha is None:
            continue

        debito = limpiar_valor(fila.get("debito", 0))
        credito = limpiar_valor(fila.get("credito", 0))

        if debito > 0:
            movimientos.append(Movimiento(
                fecha=fecha,
                valor=debito,
                naturaleza="D",
                descripcion=str(fila.get("descripcion", "") or ""),
                referencia=str(fila.get("referencia", "") or ""),
                banco=nombre_banco,
                fuente="banco",
            ))

        if credito > 0:
            movimientos.append(Movimiento(
                fecha=fecha,
                valor=credito,
                naturaleza="C",
                descripcion=str(fila.get("descripcion", "") or ""),
                referencia=str(fila.get("referencia", "") or ""),
                banco=nombre_banco,
                fuente="banco",
            ))

    return movimientos
