import pandas as pd

from .base import Movimiento, limpiar_valor, normalizar_fecha, requerir_columnas


def parsear_contabilidad(archivo, nombre_banco: str) -> list[Movimiento]:
    """
    Parser para el movimiento contable.
    Formato único para todos los bancos:
    Fecha | Documento | Concepto | Débitos | Créditos | Saldo
    """
    df = pd.read_excel(archivo, engine="openpyxl")
    df.columns = [str(col).strip() for col in df.columns]

    df = df.rename(columns={
        "Fecha": "fecha",
        "Documento": "documento",
        "DESCRIPCION": "descripcion",
        "Descripción": "descripcion",
        "Descripcion": "descripcion",
        "CONCEPTO": "descripcion",
        "Concepto": "descripcion",
        "Débitos": "debito",
        "Debitos": "debito",
        "Créditos": "credito",
        "Creditos": "credito",
    })

    requerir_columnas(df, ["fecha"], "contabilidad")
    if "debito" not in df.columns and "credito" not in df.columns:
        raise ValueError(
            "El auxiliar contable no contiene columnas de débitos ni créditos. "
            f"Columnas encontradas: {list(df.columns)}"
        )

    if "debito" not in df.columns:
        df["debito"] = 0.0
    if "credito" not in df.columns:
        df["credito"] = 0.0

    df["debito"] = df["debito"].apply(limpiar_valor)
    df["credito"] = df["credito"].apply(limpiar_valor)

    # Eliminar fila de totales: suele traer valores en ambas columnas a la vez.
    df = df[~((df["debito"] > 0) & (df["credito"] > 0))]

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
                referencia=str(fila.get("documento", "") or ""),
                banco=nombre_banco,
                fuente="contabilidad",
            ))

        if credito > 0:
            movimientos.append(Movimiento(
                fecha=fecha,
                valor=credito,
                naturaleza="C",
                descripcion=str(fila.get("descripcion", "") or ""),
                referencia=str(fila.get("documento", "") or ""),
                banco=nombre_banco,
                fuente="contabilidad",
            ))

    return movimientos
