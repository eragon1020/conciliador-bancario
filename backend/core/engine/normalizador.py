from ..parsers.base import Movimiento
from ..parsers.occidente import parsear_occidente
from ..parsers.contabilidad import parsear_contabilidad
from ..parsers.bancolombia import parsear_bancolombia
from ..parsers.colpatria import parsear_colpatria
from ..parsers.davivienda import parsear_davivienda


BANCOS_DISPONIBLES = {
    "occidente": parsear_occidente,
    "bancolombia": parsear_bancolombia,
    "colpatria": parsear_colpatria,
    "davivienda": parsear_davivienda,
}


def normalizar(
    archivo_banco,
    archivo_contabilidad,
    banco: str,
) -> tuple[list[Movimiento], list[Movimiento]]:
    """
    Recibe el archivo del banco (ruta o buffer), el auxiliar contable y el código del banco.
    Retorna dos listas normalizadas: movimientos del banco y de contabilidad.
    """
    banco = banco.lower().strip()

    if banco not in BANCOS_DISPONIBLES:
        raise ValueError(
            f"Banco '{banco}' no soportado. "
            f"Opciones: {list(BANCOS_DISPONIBLES.keys())}"
        )

    parser_banco = BANCOS_DISPONIBLES[banco]

    movimientos_banco = parser_banco(archivo_banco, nombre_banco=banco)
    movimientos_contabilidad = parsear_contabilidad(
        archivo_contabilidad, nombre_banco=banco
    )

    return movimientos_banco, movimientos_contabilidad
