from ..parsers.base import Movimiento


def clasificar_partidas(resultado_cruce: dict) -> dict:
    """
    Clasifica las partidas no cruzadas en las 4 categorias
    de la conciliacion bancaria y calcula los totales.

    Regla 1: Credito banco, no en contabilidad debito
             -> Consignaciones y ND pendientes por registrar en libros (+)
    Regla 2: Debito banco, no en contabilidad credito
             -> Giros y NC pendientes por registrar en libros (-)
    Regla 3: Credito contabilidad, no en banco debito
             -> Cheques pendientes de cobro en extracto (+)
    Regla 4: Debito contabilidad, no en banco credito
             -> Notas debito no registradas en extracto (-)
    """

    regla1: list[Movimiento] = resultado_cruce["regla1"]
    regla2: list[Movimiento] = resultado_cruce["regla2"]
    regla3: list[Movimiento] = resultado_cruce["regla3"]
    regla4: list[Movimiento] = resultado_cruce["regla4"]

    total_regla1 = sum(m.valor for m in regla1)
    total_regla2 = sum(m.valor for m in regla2)
    total_regla3 = sum(m.valor for m in regla3)
    total_regla4 = sum(m.valor for m in regla4)

    return {
        "consignaciones_pendientes": {
            "partidas": regla1,
            "total": total_regla1,
        },
        "giros_pendientes": {
            "partidas": regla2,
            "total": total_regla2,
        },
        "cheques_pendientes": {
            "partidas": regla3,
            "total": total_regla3,
        },
        "notas_debito_pendientes": {
            "partidas": regla4,
            "total": total_regla4,
        },
    }


def calcular_saldo_libros(
    saldo_extracto: float,
    clasificacion: dict,
) -> float:
    """
    Aplica la formula de conciliacion:
    Saldo extracto
    + Consignaciones y ND pendientes       (regla1)
    - Giros y NC pendientes                (regla2)
    + Cheques pendientes de cobro          (regla3)
    - Notas debito no registradas          (regla4)
    = Saldo segun libros
    """
    return (
        saldo_extracto
        + clasificacion["consignaciones_pendientes"]["total"]
        - clasificacion["giros_pendientes"]["total"]
        + clasificacion["cheques_pendientes"]["total"]
        - clasificacion["notas_debito_pendientes"]["total"]
    )


def analizar_descuadre(
    saldo_extracto: float,
    saldo_libros_declarado: float,
    clasificacion: dict,
) -> dict:
    """
    Analiza y diagnostica exactamente de cuanto es la diferencia y busca coincidencia
    de partidas especificas que podrian estar causando el descuadre.
    """
    saldo_calculado = calcular_saldo_libros(saldo_extracto, clasificacion)
    diferencia = round(saldo_libros_declarado - saldo_calculado, 2)
    abs_diff = abs(diferencia)

    posibles_causas = []

    reglas_info = [
        ("consignaciones_pendientes", 1, "Regla 1: Consignaciones y ND pendientes por registrar en libros"),
        ("giros_pendientes", 2, "Regla 2: Giros y NC pendientes por registrar en libros"),
        ("cheques_pendientes", 3, "Regla 3: Cheques pendientes de cobro en extracto"),
        ("notas_debito_pendientes", 4, "Regla 4: Notas débito no registradas en extracto"),
    ]

    for key, num_regla, desc_regla in reglas_info:
        partidas = clasificacion[key]["partidas"]
        for p in partidas:
            val = p.valor if hasattr(p, "valor") else p.get("valor", 0)
            if abs(val - abs_diff) < 0.01:
                posibles_causas.append(
                    {
                        "regla": num_regla,
                        "descripcion_regla": desc_regla,
                        "coincidencia_exacta": True,
                        "partida": {
                            "descripcion": p.descripcion if hasattr(p, "descripcion") else p.get("descripcion", ""),
                            "valor": val,
                            "fecha": str(p.fecha) if hasattr(p, "fecha") else str(p.get("fecha", "")),
                        },
                    }
                )

    return {
        "diferencia": diferencia,
        "saldo_extracto": saldo_extracto,
        "saldo_libros_declarado": saldo_libros_declarado,
        "saldo_libros_calculado": saldo_calculado,
        "totales_reglas": {
            "regla1": clasificacion["consignaciones_pendientes"]["total"],
            "regla2": clasificacion["giros_pendientes"]["total"],
            "regla3": clasificacion["cheques_pendientes"]["total"],
            "regla4": clasificacion["notas_debito_pendientes"]["total"],
        },
        "posibles_causas": posibles_causas,
    }