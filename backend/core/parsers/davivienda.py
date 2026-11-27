import pandas as pd

from .base import Movimiento, limpiar_valor, normalizar_fecha, requerir_columnas


def parsear_davivienda(archivo, nombre_banco: str = "Davivienda") -> list[Movimiento]:
    """
    Parser para extractos de Davivienda.
    Formato: Fecha | Doc. | Tran | Ofi. | Desc Mot. | Valor Total |
             Valor Cheque | ID Origen/Destino | Referencia 1 | Terminal |
             Fecha Movto. | Ciudad | Valor Saldo
    La naturaleza se infiere de la columna Tran:
    - 'Notas Credito' -> C
    - 'Notas Debito'  -> D
    """
    df = pd.read_excel(archivo, engine="openpyxl")
    df.columns = [str(col).strip() for col in df.columns]

    df = df.rename(columns={
        "Fecha": "fecha",
        "Doc.": "referencia",
        "Tran": "tipo",
        "Desc Mot.": "descripcion",
        "Valor Total": "valor",
    })

    requerir_columnas(df, ["fecha", "valor", "tipo"], "Davivienda")

    movimientos = []
    for _, fila in df.iterrows():
        fecha = normalizar_fecha(fila.get("fecha"))
        if fecha is None:
            continue

        valor = limpiar_valor(fila.get("valor", 0))
        if valor == 0:
            continue

        tipo = str(fila.get("tipo", "") or "").strip().lower()
        if "credito" in tipo or "crédito" in tipo:
            naturaleza = "C"
        elif "debito" in tipo or "débito" in tipo:
            naturaleza = "D"
        else:
            continue

        movimientos.append(Movimiento(
            fecha=fecha,
            valor=valor,
            naturaleza=naturaleza,
            descripcion=str(fila.get("descripcion", "") or ""),
            referencia=str(fila.get("referencia", "") or ""),
            banco=nombre_banco,
            fuente="banco",
        ))

    return movimientos
