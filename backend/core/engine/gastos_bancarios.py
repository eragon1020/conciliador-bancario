GASTOS_BANCARIOS = {
    "occidente": [
        "GMF",
        "IVA COBRADO",
        "COMIS CONSIG NACIONAL EN AVAL",
        "INTERESES DE SOBREGIRO",
        "CUOTA DE MANEJO RED PUBLICA INTERNET",
    ],
    "davivienda": [
        "GMF GRAVAMEN MVTO FINANCIERO",
        "COBRO IVA SERVICIOS FINANCIEROS",
        "COBRO CUOTA DE MANEJO TARJETA DEBITO",
        "COBRO SERVICIO MANEJO PORTAL",
        "INTERESES DE SOBREGIRO",
        "COBRO PAGO PROVEEDORES OTROS BANCOS",
    ],
    "colpatria": [
        "CN COBRO MES ACH 0526",
        "COM.IVA MES B.VIR",
        "COM.IVA MES P.EMP",
        "COM.MES B.VIRTUAL",
        "COM.MES PAGO EMPR",
        "CREDIFACIL DB FONDOM",
    ],
    "bancolombia": [
        "IMPTO GOBIERNO 4X1000",
        "COBRO IVA COMISION QR",
        "COBRO IVA PAGOS AUTOMATICOS",
        "COBRO COMISION QR",
        "SERVICIO PAGO A PROVEEDORES",
        "VALOR IVA",
        "SERVICIO PAGO A OTROS BANCOS",
        "VALOR IVA CXC MON",
        "COMISION AMEX",
        "SERVICIO PAGOS A TERCEROS",
        "IVA CUOTA PLAN CANAL NEGOCIOS",
        "IVA POR COMISIONES CORRIENTE",
        "COMIS CONSIGNACION CB",
        "IMPTO GOBIERNO 4X1000 CXC",
        "CXC COMIS CONSIGNACION CB",
        "CUOTA PLAN CANAL NEGOCIOS",
        "CUOTA MANEJO TARJETA PREPAGO",
    ],
}


def es_gasto_bancario(descripcion: str, banco: str) -> bool:
    """
    Verifica si un movimiento es un gasto bancario
    basado en la descripcion y el banco.
    """
    banco = banco.lower().strip()
    descripciones = GASTOS_BANCARIOS.get(banco, [])
    descripcion_upper = descripcion.upper().strip()
    return any(gasto.upper() in descripcion_upper for gasto in descripciones)


def separar_gastos_bancarios(movimientos: list, banco: str) -> tuple:
    """
    Separa los movimientos en dos listas:
    - gastos bancarios identificados por descripcion
    - movimientos normales
    """
    gastos = []
    normales = []
    for mov in movimientos:
        if es_gasto_bancario(mov.descripcion, banco):
            gastos.append(mov)
        else:
            normales.append(mov)
    return gastos, normales


def cruzar_gastos_bancarios(
    gastos_banco: list,
    movimientos_contabilidad: list,
) -> tuple:
    """
    Intenta cruzar el total de gastos bancarios contra
    un unico credito en contabilidad.
    Retorna (cruzados, gastos_sin_cruzar, contabilidad_restante)
    """
    if not gastos_banco:
        return [], [], movimientos_contabilidad

    total_gastos = round(sum(m.valor for m in gastos_banco), 2)

    # Buscar en contabilidad un credito que coincida con el total
    contabilidad_creditos = [
        m for m in movimientos_contabilidad if m.naturaleza == "C"
    ]

    match = None
    for mov in contabilidad_creditos:
        if abs(mov.valor - total_gastos) <= 1.0:  # tolerancia de $1
            match = mov
            break

    if match:
        # Usamos el índice (identidad posicional) en vez de '!=' por valor:
        # Movimiento es un dataclass con __eq__ por valor, así que un filtro
        # "if m != match" eliminaría TODOS los movimientos idénticos a match
        # (ej. dos comisiones iguales el mismo día), no solo el que hizo match.
        idx = movimientos_contabilidad.index(match)
        contabilidad_restante = (
            movimientos_contabilidad[:idx] + movimientos_contabilidad[idx + 1 :]
        )
        return gastos_banco, [], contabilidad_restante
    else:
        return [], gastos_banco, movimientos_contabilidad
