from dataclasses import dataclass
from datetime import date

import pandas as pd


@dataclass
class Movimiento:
    """
    Esquema normalizado que produce cualquier parser.
    Todos los parsers (banco y contabilidad) deben retornar una lista de Movimiento.
    """

    fecha: date
    valor: float          # siempre positivo
    naturaleza: str       # 'D' = debito | 'C' = credito
    descripcion: str
    referencia: str
    banco: str            # nombre del banco
    fuente: str           # 'banco' | 'contabilidad'


def limpiar_valor(valor) -> float:
    """Convierte valores con simbolos de moneda y separadores a float positivo."""
    if valor is None:
        return 0.0
    try:
        if pd.isnull(valor):
            return 0.0
    except (TypeError, ValueError):
        pass

    if isinstance(valor, (int, float)):
        return abs(float(valor))

    texto = str(valor).replace("$", "").replace(" ", "").strip()
    if not texto:
        return 0.0

    # Formato colombiano: 1.234.567,89 -> 1234567.89
    texto = texto.replace(".", "").replace(",", ".")
    try:
        return abs(float(texto))
    except ValueError:
        return 0.0


def requerir_columnas(df: pd.DataFrame, columnas: list[str], origen: str) -> None:
    """Lanza un ValueError legible cuando al archivo le faltan columnas requeridas."""
    faltantes = [col for col in columnas if col not in df.columns]
    if faltantes:
        raise ValueError(
            f"El archivo de {origen} no contiene las columnas requeridas {faltantes}. "
            f"Columnas encontradas: {list(df.columns)}"
        )


def normalizar_fecha(valor):
    """Convierte fechas de Excel en objetos date, tolerando formatos comunes."""
    if valor is None:
        return None

    texto = None
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        if float(valor).is_integer():
            texto = str(int(valor))
    elif isinstance(valor, str):
        texto = valor.strip()

    if texto and texto.isdigit() and len(texto) == 8:
        fecha = pd.to_datetime(texto, format="%Y%m%d", errors="coerce")
        return None if pd.isnull(fecha) else fecha.date()

    fecha = pd.to_datetime(valor, errors="coerce")
    return None if pd.isnull(fecha) else fecha.date()
