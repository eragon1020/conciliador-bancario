from ..parsers.base import Movimiento
from .gastos_bancarios import separar_gastos_bancarios, cruzar_gastos_bancarios


def cruzar_movimientos(
    movimientos_banco: list[Movimiento],
    movimientos_contabilidad: list[Movimiento],
    banco: str = "",
) -> dict:
    # PASO 1 — Separar gastos bancarios
    gastos_banco, movimientos_banco_normales = separar_gastos_bancarios(
        movimientos_banco, banco
    )

    # PASO 2 — Cruzar gastos bancarios
    gastos_cruzados, gastos_sin_cruzar, contabilidad_restante = cruzar_gastos_bancarios(
        gastos_banco, movimientos_contabilidad
    )

    # PASO 3 — Cruce normal
    banco_creditos = sorted(
        [m for m in movimientos_banco_normales if m.naturaleza == "C"],
        key=lambda m: m.valor,
    )
    banco_debitos = sorted(
        [m for m in movimientos_banco_normales if m.naturaleza == "D"],
        key=lambda m: m.valor,
    )
    conta_debitos = sorted(
        [m for m in contabilidad_restante if m.naturaleza == "D"],
        key=lambda m: m.valor,
    )
    conta_creditos = sorted(
        [m for m in contabilidad_restante if m.naturaleza == "C"],
        key=lambda m: m.valor,
    )

    cruzados = list(gastos_cruzados)
    cruzados_con_diferencia = []
    regla1 = []
    regla2 = list(gastos_sin_cruzar)
    regla3 = []
    regla4 = []

    # Cruzar creditos banco vs debitos contabilidad
    conta_debitos_disponibles = list(conta_debitos)
    for mov in banco_creditos:
        match = _buscar_match(mov.valor, conta_debitos_disponibles)
        if match:
            diferencia = round(mov.valor - match.valor, 2)
            if diferencia != 0:
                cruzados_con_diferencia.append({
                    "banco": mov,
                    "contabilidad": match,
                    "diferencia": diferencia,
                })
            cruzados.append((mov, match))
            conta_debitos_disponibles.remove(match)
        else:
            regla1.append(mov)

    # Cruzar debitos banco vs creditos contabilidad
    conta_creditos_disponibles = list(conta_creditos)
    for mov in banco_debitos:
        match = _buscar_match(mov.valor, conta_creditos_disponibles)
        if match:
            diferencia = round(mov.valor - match.valor, 2)
            if diferencia != 0:
                cruzados_con_diferencia.append({
                    "banco": mov,
                    "contabilidad": match,
                    "diferencia": diferencia,
                })
            cruzados.append((mov, match))
            conta_creditos_disponibles.remove(match)
        else:
            regla2.append(mov)

    regla3 = conta_creditos_disponibles
    regla4 = conta_debitos_disponibles

    return {
        "cruzados": cruzados,
        "cruzados_con_diferencia": cruzados_con_diferencia,
        "regla1": regla1,
        "regla2": regla2,
        "regla3": regla3,
        "regla4": regla4,
        "gastos_bancarios_cruzados": gastos_cruzados,
    }


def _buscar_match(valor: float, lista: list[Movimiento], tolerancia: float = 1.0) -> Movimiento | None:
    for mov in lista:
        if abs(mov.valor - valor) <= tolerancia:
            return mov
    return None