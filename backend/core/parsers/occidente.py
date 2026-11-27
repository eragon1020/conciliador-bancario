import pandas as pd

from .base import Movimiento, limpiar_valor, normalizar_fecha, requerir_columnas


def _arreglar_encoding(columna: str) -> str:
    """Repara nombres de columna con mojibake (ej. 'DÃ©bitos' -> 'Débitos')."""
    if "Ã" not in columna and "Â" not in columna:
        return columna
    try:
        return columna.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return columna


def parsear_occidente(archivo, nombre_banco: str = "Occidente") -> list[Movimiento]:
    """
    Parser para extractos del Banco de Occidente.
    Formato: Fecha Movimiento | Código Transacción | Nombre Transacción |
             Débitos | Créditos | Valor Efectivo | Valor Cheque | Número Transacción
    """
    df = pd.read_excel(archivo, engine="openpyxl")

    # Occidente suele exportar columnas con problemas de encoding UTF-8 (mojibake).
    df.columns = [_arreglar_encoding(str(col)).strip() for col in df.columns]

    df = df.rename(columns={
        "Fecha Movimiento": "fecha",
        "Nombre Transacción": "descripcion",
        "Nombre Transaccion": "descripcion",
        "Débitos": "debito",
        "Debitos": "debito",
        "Créditos": "credito",
        "Creditos": "credito",
        "Número Transacción": "referencia",
        "Numero Transaccion": "referencia",
    })

    requerir_columnas(df, ["fecha"], "Occidente")
    if "debito" not in df.columns and "credito" not in df.columns:
        raise ValueError(
            "El archivo de Occidente no contiene columnas de débitos ni créditos. "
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
