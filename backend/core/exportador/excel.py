import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import date


def exportar_conciliacion(
    nombre_banco: str,
    numero_cuenta: str,
    tipo_cuenta: str,
    fecha_corte: date,
    periodo: str,
    saldo_extracto: float,
    clasificacion: dict,
    saldo_libros_declarado: float,
    saldo_libros_calculado: float,
    salida,
):
    """Genera el Excel institucional de conciliación.

    ``salida`` puede ser una ruta o un objeto tipo archivo (por ejemplo ``BytesIO``).
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Conciliacion"

    fuente_titulo = Font(bold=True, size=11)
    fuente_header = Font(bold=True, size=10)
    fill_header = PatternFill("solid", fgColor="1F4E79")
    fuente_header_blanca = Font(bold=True, color="FFFFFF", size=10)
    fill_seccion = PatternFill("solid", fgColor="D6E4F0")
    borde = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    centrado = Alignment(horizontal="center", vertical="center")
    formato_numero = '#,##0.00'

    anchos = [15, 20, 40, 15, 15, 15]
    for i, ancho in enumerate(anchos, 1):
        ws.column_dimensions[get_column_letter(i)].width = ancho

    fila = 1

    fecha_corte_str = fecha_corte.strftime("%d/%m/%Y") if hasattr(fecha_corte, "strftime") else str(fecha_corte)

    ws.merge_cells(f"A{fila}:B{fila}")
    ws[f"A{fila}"] = "PROCESO"
    ws[f"A{fila}"].font = fuente_titulo
    ws[f"A{fila}"].alignment = centrado
    ws.merge_cells(f"C{fila}:D{fila}")
    ws[f"C{fila}"] = "ADMINISTRACION DE PERSONAL"
    ws[f"C{fila}"].alignment = centrado
    ws[f"E{fila}"] = "CODIGO"
    ws[f"E{fila}"].font = fuente_titulo
    fila += 1

    ws.merge_cells(f"A{fila}:B{fila}")
    ws[f"A{fila}"] = "FORMATO"
    ws[f"A{fila}"].font = fuente_titulo
    ws[f"A{fila}"].alignment = centrado
    ws.merge_cells(f"C{fila}:D{fila}")
    ws[f"C{fila}"] = "CONCILIACION BANCARIA"
    ws[f"C{fila}"].alignment = centrado
    ws[f"E{fila}"] = "VERSION"
    ws[f"E{fila}"].font = fuente_titulo
    ws[f"F{fila}"] = 1
    fila += 2

    ws[f"A{fila}"] = "FECHA"
    ws[f"A{fila}"].font = fuente_titulo
    ws[f"B{fila}"] = fecha_corte_str
    ws[f"C{fila}"] = "PERIODO"
    ws[f"C{fila}"].font = fuente_titulo
    ws[f"D{fila}"] = periodo
    fila += 1

    ws[f"A{fila}"] = "NOMBRE BANCO"
    ws[f"A{fila}"].font = fuente_titulo
    ws[f"B{fila}"] = str(nombre_banco).upper()
    ws[f"C{fila}"] = "NOMBRE CUENTA"
    ws[f"C{fila}"].font = fuente_titulo
    ws[f"D{fila}"] = str(tipo_cuenta).upper()
    ws[f"E{fila}"] = str(numero_cuenta)
    fila += 2

    total_r1 = clasificacion["consignaciones_pendientes"]["total"]
    total_r2 = clasificacion["giros_pendientes"]["total"]
    total_r3 = clasificacion["cheques_pendientes"]["total"]
    total_r4 = clasificacion["notas_debito_pendientes"]["total"]

    diferencia = round(saldo_libros_declarado - saldo_libros_calculado, 2)

    ecuacion = [
        ("Saldo segun extracto Bancario a", fecha_corte_str, saldo_extracto, "DIFERENCIA", diferencia),
        ("+  Consignaciones y Notas Debito pendiente por registrar en libros", "", total_r1, "", ""),
        ("-  Giros, Cheques y Nc pendientes por registrar en libros", "", total_r2, "", ""),
        ("+  Cheques pendientes de cobro en extracto", "", total_r3, "", ""),
        ("-  Nc, Traslado y Giros no registrados en extracto", "", total_r4, "", ""),
        ("Saldo segun libro Bancos (calculado)", "", saldo_libros_calculado, "", ""),
    ]

    for eq in ecuacion:
        ws[f"A{fila}"] = eq[0]
        ws[f"B{fila}"] = eq[1]
        if eq[2] != "":
            ws[f"D{fila}"] = eq[2]
            ws[f"D{fila}"].number_format = formato_numero
        ws[f"E{fila}"] = eq[3]
        if eq[4] != "":
            ws[f"F{fila}"] = eq[4]
            ws[f"F{fila}"].number_format = formato_numero
        fila += 1

    fila += 1
    ws.merge_cells(f"A{fila}:C{fila}")
    ws[f"A{fila}"] = "SUMAS IGUALES $"
    ws[f"A{fila}"].font = fuente_titulo
    ws[f"D{fila}"] = saldo_libros_calculado
    ws[f"D{fila}"].number_format = formato_numero
    ws[f"D{fila}"].border = borde
    ws[f"F{fila}"] = saldo_libros_declarado
    ws[f"F{fila}"].number_format = formato_numero
    ws[f"F{fila}"].border = borde
    fila += 2

    secciones = [
        ("CONSIGNACIONES Y NOTAS DEBITO PENDIENTES POR REGISTRAR EN LIBROS", "consignaciones_pendientes"),
        ("GIROS Y NC PENDIENTES POR REGISTRAR EN LIBROS", "giros_pendientes"),
        ("CHEQUES PENDIENTES DE COBRO EXTRACTO", "cheques_pendientes"),
        ("NOTAS DEBITO NO REGISTRADAS EN EXTRACTO", "notas_debito_pendientes"),
    ]

    for titulo_seccion, clave in secciones:
        ws.merge_cells(f"A{fila}:E{fila}")
        ws[f"A{fila}"] = titulo_seccion
        ws[f"A{fila}"].font = fuente_header_blanca
        ws[f"A{fila}"].fill = fill_header
        ws[f"A{fila}"].alignment = centrado
        ws[f"F{fila}"] = clasificacion[clave]["total"]
        ws[f"F{fila}"].font = fuente_titulo
        ws[f"F{fila}"].number_format = formato_numero
        ws[f"F{fila}"].border = borde
        fila += 1

        ws[f"A{fila}"] = "FECHA"
        ws[f"A{fila}"].font = fuente_header
        ws[f"A{fila}"].fill = fill_seccion
        ws[f"A{fila}"].alignment = centrado

        ws[f"B{fila}"] = "CHE/DOC"
        ws[f"B{fila}"].font = fuente_header
        ws[f"B{fila}"].fill = fill_seccion
        ws[f"B{fila}"].alignment = centrado

        ws.merge_cells(f"C{fila}:E{fila}")
        ws[f"C{fila}"] = "DESCRIPCION"
        ws[f"C{fila}"].font = fuente_header
        ws[f"C{fila}"].fill = fill_seccion
        ws[f"C{fila}"].alignment = centrado

        ws[f"F{fila}"] = "VALOR"
        ws[f"F{fila}"].font = fuente_header
        ws[f"F{fila}"].fill = fill_seccion
        ws[f"F{fila}"].alignment = centrado
        fila += 1

        partidas = clasificacion[clave]["partidas"]
        if partidas:
            for mov in partidas:
                fecha_mov = mov.fecha.strftime("%d/%m/%Y") if hasattr(mov.fecha, "strftime") else str(mov.fecha)
                ws[f"A{fila}"] = fecha_mov
                ws[f"B{fila}"] = mov.referencia
                ws[f"C{fila}"] = mov.descripcion
                ws[f"F{fila}"] = mov.valor
                ws[f"F{fila}"].number_format = formato_numero
                fila += 1
        else:
            ws[f"A{fila}"] = "-"
            fila += 1

        fila += 1

    # Tabla de cruces con diferencia
    cruzados_con_diferencia = clasificacion.get("cruzados_con_diferencia", [])
    if cruzados_con_diferencia:
        fila += 1
        ws.merge_cells(f"A{fila}:F{fila}")
        ws[f"A{fila}"] = "CRUCES CON DIFERENCIA - REQUIEREN AJUSTE CONTABLE"
        ws[f"A{fila}"].font = Font(bold=True, color="FFFFFF", size=10)
        ws[f"A{fila}"].fill = PatternFill("solid", fgColor="C00000")
        ws[f"A{fila}"].alignment = centrado
        fila += 1

        for col, titulo in [
            ("A", "FECHA"), ("B", "CHE/DOC"), ("C", "DESCRIPCION"),
            ("D", "VALOR BANCO"), ("E", "VALOR CONTA"), ("F", "DIFERENCIA")
        ]:
            ws[f"{col}{fila}"] = titulo
            ws[f"{col}{fila}"].font = fuente_header
            ws[f"{col}{fila}"].fill = fill_seccion
            ws[f"{col}{fila}"].alignment = centrado
        fila += 1

        for item in cruzados_con_diferencia:
            mov_banco = item["banco"]
            mov_conta = item["contabilidad"]
            dif = item["diferencia"]
            fecha_str = mov_banco.fecha.strftime("%d/%m/%Y") if hasattr(mov_banco.fecha, "strftime") else str(mov_banco.fecha)
            ws[f"A{fila}"] = fecha_str
            ws[f"B{fila}"] = mov_banco.referencia
            ws[f"C{fila}"] = mov_banco.descripcion
            ws[f"D{fila}"] = mov_banco.valor
            ws[f"D{fila}"].number_format = formato_numero
            ws[f"E{fila}"] = mov_conta.valor
            ws[f"E{fila}"].number_format = formato_numero
            ws[f"F{fila}"] = dif
            ws[f"F{fila}"].number_format = formato_numero
            fila += 1

        fila += 1

    fila += 1
    ws[f"A{fila}"] = "Elaborado:"
    ws[f"C{fila}"] = "Revisado:"
    ws[f"E{fila}"] = "Aprobado:"

    wb.save(salida)
    return salida
