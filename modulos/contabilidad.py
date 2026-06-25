"""
Módulo principal de lógica contable.
v2.0 — Asientos de cierre automáticos + Razones Financieras
"""

import json
import os
from datetime import datetime

ARCHIVO_DATOS = os.path.join(os.path.dirname(__file__), '..', 'data', 'libro_diario.json')

IVA_TASA = 0.13  # 13% El Salvador

CUENTAS = {
    # ACTIVO CORRIENTE
    "1101": "Caja",
    "1102": "Bancos",
    "1103": "Clientes",
    "1104": "Cuentas por Cobrar",
    "1105": "Inventario de Suministros",
    "1106": "IVA Crédito Fiscal",

    # ACTIVO NO CORRIENTE
    "1201": "Edificio del Hotel",
    "1202": "Mobiliario",
    "1203": "Equipo de Oficina",
    "1204": "Equipo de Cocina",
    "1205": "Vehículos",
    "1206": "Depreciación Acumulada",

    # PASIVO CORRIENTE
    "2101": "Proveedores",
    "2102": "Sueldos por Pagar",
    "2103": "Impuestos por Pagar",
    "2104": "IVA Débito Fiscal",

    # PASIVO NO CORRIENTE
    "2201": "Préstamos Bancarios",

    # PATRIMONIO
    "3101": "Capital Social",
    "3102": "Utilidades Retenidas",
    "3103": "Resultado del Ejercicio",

    # INGRESOS
    "4101": "Ingresos por Hospedaje",
    "4102": "Ingresos por Restaurante",
    "4103": "Ingresos por Lavandería",
    "4104": "Ingresos por Eventos",
    "4105": "Ingresos por Turismo",

    # COSTOS
    "5101": "Costos de Restaurante",
    "5102": "Costos de Lavandería",

    # GASTOS ADMINISTRATIVOS
    "6101": "Sueldos",
    "6102": "Energía Eléctrica",
    "6103": "Agua",
    "6104": "Internet",
    "6105": "Papelería",

    # GASTOS DE OPERACIÓN
    "6201": "Limpieza",
    "6202": "Seguridad",
    "6203": "Mantenimiento",
    "6204": "Publicidad",
}

SUBCATEGORIAS = {
    "1101": "Activo Corriente",
    "1102": "Activo Corriente",
    "1103": "Activo Corriente",
    "1104": "Activo Corriente",
    "1105": "Activo Corriente",
    "1106": "Activo Corriente",
    "1201": "Activo No Corriente",
    "1202": "Activo No Corriente",
    "1203": "Activo No Corriente",
    "1204": "Activo No Corriente",
    "1205": "Activo No Corriente",
    "1206": "Activo No Corriente",
    "2101": "Pasivo Corriente",
    "2102": "Pasivo Corriente",
    "2103": "Pasivo Corriente",
    "2104": "Pasivo Corriente",
    "2201": "Pasivo No Corriente",
    "3101": "Patrimonio",
    "3102": "Patrimonio",
    "3103": "Patrimonio",
    "4101": "Ingresos",
    "4102": "Ingresos",
    "4103": "Ingresos",
    "4104": "Ingresos",
    "4105": "Ingresos",
    "5101": "Costos",
    "5102": "Costos",
    "6101": "Gastos Administrativos",
    "6102": "Gastos Administrativos",
    "6103": "Gastos Administrativos",
    "6104": "Gastos Administrativos",
    "6105": "Gastos Administrativos",
    "6201": "Gastos de Operación",
    "6202": "Gastos de Operación",
    "6203": "Gastos de Operación",
    "6204": "Gastos de Operación",
}

def tipo_cuenta(codigo):
    if codigo.startswith("1"): return "Activo"
    elif codigo.startswith("2"): return "Pasivo"
    elif codigo.startswith("3"): return "Patrimonio"
    elif codigo.startswith("4"): return "Ingreso"
    elif codigo.startswith("5"): return "Costo"
    elif codigo.startswith("6"): return "Gasto"
    return "Desconocido"

def calcular_iva(monto_sin_iva):
    return round(monto_sin_iva * IVA_TASA, 2)

def desglosar_iva(monto_con_iva):
    base = round(monto_con_iva / (1 + IVA_TASA), 2)
    iva  = round(monto_con_iva - base, 2)
    return base, iva

def cargar_datos():
    if not os.path.exists(ARCHIVO_DATOS):
        return []
    with open(ARCHIVO_DATOS, 'r', encoding='utf-8') as f:
        return json.load(f)

def guardar_datos(asientos):
    os.makedirs(os.path.dirname(ARCHIVO_DATOS), exist_ok=True)
    with open(ARCHIVO_DATOS, 'w', encoding='utf-8') as f:
        json.dump(asientos, f, ensure_ascii=False, indent=2)

def registrar_asiento(fecha, descripcion, partidas):
    total_debe  = sum(p['debe']  for p in partidas)
    total_haber = sum(p['haber'] for p in partidas)
    if round(total_debe, 2) != round(total_haber, 2):
        raise ValueError(f"El asiento no cuadra: Debe={total_debe:.2f} | Haber={total_haber:.2f}")
    asientos  = cargar_datos()
    nuevo_id  = len(asientos) + 1
    asiento   = {
        "id": nuevo_id,
        "fecha": fecha,
        "descripcion": descripcion,
        "partidas": partidas,
        "total_debe": total_debe,
        "total_haber": total_haber,
        "registrado_en": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    asientos.append(asiento)
    guardar_datos(asientos)
    return asiento

def obtener_libro_diario():
    return cargar_datos()

def eliminar_asiento(asiento_id):
    asientos = cargar_datos()
    asientos = [a for a in asientos if a['id'] != asiento_id]
    guardar_datos(asientos)

def obtener_libro_mayor():
    asientos = cargar_datos()
    mayor    = {}
    for asiento in asientos:
        for partida in asiento['partidas']:
            codigo = partida['codigo']
            if codigo not in mayor:
                mayor[codigo] = {
                    "codigo": codigo,
                    "nombre": CUENTAS.get(codigo, partida.get('nombre', codigo)),
                    "tipo": tipo_cuenta(codigo),
                    "subcategoria": SUBCATEGORIAS.get(codigo, tipo_cuenta(codigo)),
                    "movimientos": [],
                    "total_debe": 0.0,
                    "total_haber": 0.0,
                }
            mayor[codigo]['movimientos'].append({
                "fecha": asiento['fecha'],
                "descripcion": asiento['descripcion'],
                "debe": partida['debe'],
                "haber": partida['haber'],
            })
            mayor[codigo]['total_debe']  += partida['debe']
            mayor[codigo]['total_haber'] += partida['haber']
    for codigo, cuenta in mayor.items():
        cuenta['saldo'] = cuenta['total_debe'] - cuenta['total_haber']
    return mayor

def obtener_balanza():
    mayor = obtener_libro_mayor()
    filas = []
    total_debe = total_haber = 0.0
    for codigo in sorted(mayor.keys()):
        cuenta = mayor[codigo]
        filas.append({
            "codigo": codigo,
            "nombre": cuenta['nombre'],
            "tipo":   cuenta['tipo'],
            "debe":   cuenta['total_debe'],
            "haber":  cuenta['total_haber'],
        })
        total_debe  += cuenta['total_debe']
        total_haber += cuenta['total_haber']
    return {
        "filas": filas,
        "total_debe":  total_debe,
        "total_haber": total_haber,
        "cuadra": round(total_debe, 2) == round(total_haber, 2)
    }

def obtener_balance_general():
    mayor = obtener_libro_mayor()
    activo_corriente = activo_no_corriente = {}
    pasivo_corriente = pasivo_no_corriente = {}
    patrimonio = {}
    activo_corriente    = {}
    activo_no_corriente = {}
    pasivo_corriente    = {}
    pasivo_no_corriente = {}
    patrimonio          = {}

    for codigo, cuenta in mayor.items():
        saldo = cuenta['saldo']
        sub   = cuenta.get('subcategoria', '')
        entrada = {"nombre": cuenta['nombre'], "saldo": saldo, "subcategoria": sub}
        if sub == "Activo Corriente":       activo_corriente[codigo]    = entrada
        elif sub == "Activo No Corriente":  activo_no_corriente[codigo] = entrada
        elif sub == "Pasivo Corriente":     pasivo_corriente[codigo]    = entrada
        elif sub == "Pasivo No Corriente":  pasivo_no_corriente[codigo] = entrada
        elif sub == "Patrimonio":           patrimonio[codigo]          = entrada

    pyg      = obtener_perdidas_ganancias()
    utilidad = pyg['utilidad_neta']

    total_act_corr    = sum(c['saldo'] for c in activo_corriente.values())
    total_act_no_corr = sum(c['saldo'] for c in activo_no_corriente.values())
    total_activos     = total_act_corr + total_act_no_corr
    total_pas_corr    = sum(abs(c['saldo']) for c in pasivo_corriente.values())
    total_pas_no_corr = sum(abs(c['saldo']) for c in pasivo_no_corriente.values())
    total_pasivos     = total_pas_corr + total_pas_no_corr
    total_patrimonio  = sum(abs(c['saldo']) for c in patrimonio.values()) + utilidad

    return {
        "activo_corriente":    activo_corriente,
        "activo_no_corriente": activo_no_corriente,
        "pasivo_corriente":    pasivo_corriente,
        "pasivo_no_corriente": pasivo_no_corriente,
        "patrimonio":          patrimonio,
        "utilidad_ejercicio":  utilidad,
        "total_activo_corriente":    total_act_corr,
        "total_activo_no_corriente": total_act_no_corr,
        "total_activos":             total_activos,
        "total_pasivo_corriente":    total_pas_corr,
        "total_pasivo_no_corriente": total_pas_no_corr,
        "total_pasivos":             total_pasivos,
        "total_patrimonio":          total_patrimonio,
        "total_pasivo_patrimonio":   total_pasivos + total_patrimonio,
        "cuadra": round(total_activos, 2) == round(total_pasivos + total_patrimonio, 2)
    }

def obtener_perdidas_ganancias():
    mayor = obtener_libro_mayor()
    ingresos = costos = gastos_admin = gastos_operacion = {}
    ingresos         = {}
    costos           = {}
    gastos_admin     = {}
    gastos_operacion = {}

    for codigo, cuenta in mayor.items():
        saldo = cuenta['saldo']
        sub   = cuenta.get('subcategoria', '')
        entrada = {"nombre": cuenta['nombre'], "monto": abs(saldo), "subcategoria": sub}
        if sub == "Ingresos":                ingresos[codigo]         = entrada
        elif sub == "Costos":               costos[codigo]            = entrada
        elif sub == "Gastos Administrativos": gastos_admin[codigo]   = entrada
        elif sub == "Gastos de Operación":  gastos_operacion[codigo] = entrada

    total_ingresos    = sum(c['monto'] for c in ingresos.values())
    total_costos      = sum(c['monto'] for c in costos.values())
    utilidad_bruta    = total_ingresos - total_costos
    total_gastos_adm  = sum(c['monto'] for c in gastos_admin.values())
    total_gastos_oper = sum(c['monto'] for c in gastos_operacion.values())
    total_gastos      = total_gastos_adm + total_gastos_oper
    utilidad_neta     = utilidad_bruta - total_gastos

    return {
        "ingresos":         ingresos,
        "costos":           costos,
        "gastos_admin":     gastos_admin,
        "gastos_operacion": gastos_operacion,
        "total_ingresos":   total_ingresos,
        "total_costos":     total_costos,
        "utilidad_bruta":   utilidad_bruta,
        "total_gastos_admin":      total_gastos_adm,
        "total_gastos_operacion":  total_gastos_oper,
        "total_gastos":     total_gastos,
        "utilidad_neta":    utilidad_neta,
        "es_utilidad":      utilidad_neta >= 0
    }

# ──────────────────────────────────────────────
# ASIENTOS DE CIERRE — GENERACIÓN AUTOMÁTICA
# ──────────────────────────────────────────────

def generar_asientos_cierre(fecha_cierre=None):
    """
    Genera los 4 asientos de cierre contable estándar.
    Retorna lista de dicts con {descripcion, partidas, total} sin guardar.
    """
    if fecha_cierre is None:
        fecha_cierre = datetime.now().strftime("%Y-%m-%d")

    mayor = obtener_libro_mayor()
    pyg   = obtener_perdidas_ganancias()

    asientos_cierre = []

    # ── Asiento 1: Cierre de Ingresos → Resultado del Ejercicio ──
    total_ingresos = pyg['total_ingresos']
    if total_ingresos > 0:
        partidas_1 = []
        for cod, c in sorted(pyg['ingresos'].items()):
            if c['monto'] > 0:
                partidas_1.append({"codigo": cod, "debe": c['monto'], "haber": 0.0})
        partidas_1.append({"codigo": "3103", "debe": 0.0, "haber": total_ingresos})
        asientos_cierre.append({
            "numero": 1,
            "descripcion": "Cierre de Ingresos — traslado al Resultado del Ejercicio",
            "fecha": fecha_cierre,
            "partidas": partidas_1,
            "total": total_ingresos,
        })

    # ── Asiento 2: Cierre de Costos → Resultado del Ejercicio ──
    total_costos = pyg['total_costos']
    if total_costos > 0:
        partidas_2 = [{"codigo": "3103", "debe": total_costos, "haber": 0.0}]
        for cod, c in sorted(pyg['costos'].items()):
            if c['monto'] > 0:
                partidas_2.append({"codigo": cod, "debe": 0.0, "haber": c['monto']})
        asientos_cierre.append({
            "numero": 2,
            "descripcion": "Cierre de Costos — traslado al Resultado del Ejercicio",
            "fecha": fecha_cierre,
            "partidas": partidas_2,
            "total": total_costos,
        })

    # ── Asiento 3: Cierre de Gastos → Resultado del Ejercicio ──
    total_gastos = pyg['total_gastos']
    if total_gastos > 0:
        partidas_3 = [{"codigo": "3103", "debe": total_gastos, "haber": 0.0}]
        todas_gastos = {**pyg['gastos_admin'], **pyg['gastos_operacion']}
        for cod, c in sorted(todas_gastos.items()):
            if c['monto'] > 0:
                partidas_3.append({"codigo": cod, "debe": 0.0, "haber": c['monto']})
        asientos_cierre.append({
            "numero": 3,
            "descripcion": "Cierre de Gastos — traslado al Resultado del Ejercicio",
            "fecha": fecha_cierre,
            "partidas": partidas_3,
            "total": total_gastos,
        })

    # ── Asiento 4: Traslado del Resultado del Ejercicio → Utilidades Retenidas ──
    utilidad_neta = pyg['utilidad_neta']
    if utilidad_neta >= 0:
        partidas_4 = [
            {"codigo": "3103", "debe": utilidad_neta,  "haber": 0.0},
            {"codigo": "3102", "debe": 0.0, "haber": utilidad_neta},
        ]
        desc_4 = "Traslado de Utilidad Neta a Utilidades Retenidas"
    else:
        perdida = abs(utilidad_neta)
        partidas_4 = [
            {"codigo": "3102", "debe": perdida, "haber": 0.0},
            {"codigo": "3103", "debe": 0.0,     "haber": perdida},
        ]
        desc_4 = "Traslado de Pérdida Neta a Utilidades Retenidas"

    asientos_cierre.append({
        "numero": 4,
        "descripcion": desc_4,
        "fecha": fecha_cierre,
        "partidas": partidas_4,
        "total": abs(utilidad_neta),
    })

    return asientos_cierre

def ejecutar_cierre_contable(fecha_cierre=None):
    """
    Registra efectivamente los asientos de cierre en el libro diario.
    Retorna los asientos registrados.
    """
    if fecha_cierre is None:
        fecha_cierre = datetime.now().strftime("%Y-%m-%d")
    cierres = generar_asientos_cierre(fecha_cierre)
    registrados = []
    for c in cierres:
        try:
            asiento = registrar_asiento(c['fecha'], c['descripcion'], c['partidas'])
            registrados.append(asiento)
        except ValueError:
            pass
    return registrados

# ──────────────────────────────────────────────
# RAZONES FINANCIERAS
# ──────────────────────────────────────────────

def _safe_div(num, den):
    """División segura que devuelve None si el denominador es 0."""
    if den == 0 or den is None:
        return None
    return round(num / den, 4)

def obtener_razones_financieras():
    """
    Calcula el conjunto completo de razones financieras.
    Grupos: Liquidez, Solvencia/Endeudamiento, Rentabilidad, Actividad.
    """
    bg  = obtener_balance_general()
    pyg = obtener_perdidas_ganancias()

    act_corr  = bg['total_activo_corriente']
    act_total = bg['total_activos']
    pas_corr  = bg['total_pasivo_corriente']
    pas_total = bg['total_pasivos']
    patrimonio = bg['total_patrimonio']
    ingresos   = pyg['total_ingresos']
    utilidad_neta  = pyg['utilidad_neta']
    utilidad_bruta = pyg['utilidad_bruta']
    total_gastos   = pyg['total_gastos']

    # Inventario y cuentas por cobrar del mayor
    mayor = obtener_libro_mayor()
    inventario  = abs(mayor.get('1105', {}).get('saldo', 0))
    cxc         = abs(mayor.get('1104', {}).get('saldo', 0)) + abs(mayor.get('1103', {}).get('saldo', 0))
    caja_bancos = abs(mayor.get('1101', {}).get('saldo', 0)) + abs(mayor.get('1102', {}).get('saldo', 0))

    activo_prueba = act_corr - inventario  # activo corriente sin inventario

    razones = {
        # ── LIQUIDEZ ──────────────────────────────────────────────
        "liquidez": {
            "titulo": "Razones de Liquidez",
            "descripcion": "Miden la capacidad del hotel para cubrir obligaciones a corto plazo.",
            "items": [
                {
                    "nombre": "Razón Corriente (Liquidez General)",
                    "formula": "Activo Corriente / Pasivo Corriente",
                    "valor": _safe_div(act_corr, pas_corr),
                    "unidad": "x",
                    "referencia": "> 1.5",
                    "interpretacion": "Por cada $1 de deuda a corto plazo, el hotel dispone de este monto en activos corrientes.",
                    "activo_corriente": act_corr,
                    "pasivo_corriente": pas_corr,
                },
                {
                    "nombre": "Prueba Ácida",
                    "formula": "(Activo Corriente − Inventario) / Pasivo Corriente",
                    "valor": _safe_div(activo_prueba, pas_corr),
                    "unidad": "x",
                    "referencia": "> 1.0",
                    "interpretacion": "Liquidez inmediata sin depender del inventario.",
                    "numerador": activo_prueba,
                    "denominador": pas_corr,
                },
                {
                    "nombre": "Razón de Efectivo (Tesorería)",
                    "formula": "(Caja + Bancos) / Pasivo Corriente",
                    "valor": _safe_div(caja_bancos, pas_corr),
                    "unidad": "x",
                    "referencia": "> 0.5",
                    "interpretacion": "Capacidad de pago inmediata solo con efectivo disponible.",
                    "numerador": caja_bancos,
                    "denominador": pas_corr,
                },
            ]
        },

        # ── SOLVENCIA / ENDEUDAMIENTO ──────────────────────────────
        "solvencia": {
            "titulo": "Razones de Solvencia y Endeudamiento",
            "descripcion": "Miden el nivel de deuda y la capacidad de pago a largo plazo.",
            "items": [
                {
                    "nombre": "Razón de Endeudamiento",
                    "formula": "Pasivo Total / Activo Total",
                    "valor": _safe_div(pas_total, act_total),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "< 50%",
                    "interpretacion": "Porcentaje del activo total financiado con deuda.",
                    "numerador": pas_total,
                    "denominador": act_total,
                },
                {
                    "nombre": "Razón Deuda/Patrimonio (Apalancamiento)",
                    "formula": "Pasivo Total / Patrimonio",
                    "valor": _safe_div(pas_total, patrimonio),
                    "unidad": "x",
                    "referencia": "< 1.0x",
                    "interpretacion": "Por cada $1 de capital propio, cuánto se debe a terceros.",
                    "numerador": pas_total,
                    "denominador": patrimonio,
                },
                {
                    "nombre": "Razón de Autonomía Financiera",
                    "formula": "Patrimonio / Activo Total",
                    "valor": _safe_div(patrimonio, act_total),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "> 50%",
                    "interpretacion": "Porcentaje del activo financiado con recursos propios.",
                    "numerador": patrimonio,
                    "denominador": act_total,
                },
                {
                    "nombre": "Solvencia Total",
                    "formula": "Activo Total / Pasivo Total",
                    "valor": _safe_div(act_total, pas_total),
                    "unidad": "x",
                    "referencia": "> 2.0x",
                    "interpretacion": "Por cada $1 de deuda total, cuántos activos respaldan al hotel.",
                    "numerador": act_total,
                    "denominador": pas_total,
                },
            ]
        },

        # ── RENTABILIDAD ───────────────────────────────────────────
        "rentabilidad": {
            "titulo": "Razones de Rentabilidad",
            "descripcion": "Miden la eficiencia del hotel para generar utilidades.",
            "items": [
                {
                    "nombre": "Margen de Utilidad Bruta",
                    "formula": "Utilidad Bruta / Ingresos Totales",
                    "valor": _safe_div(utilidad_bruta, ingresos),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "> 40%",
                    "interpretacion": "Porcentaje de ingresos que quedan después de cubrir costos directos.",
                    "numerador": utilidad_bruta,
                    "denominador": ingresos,
                },
                {
                    "nombre": "Margen de Utilidad Neta",
                    "formula": "Utilidad Neta / Ingresos Totales",
                    "valor": _safe_div(utilidad_neta, ingresos),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "> 10%",
                    "interpretacion": "De cada $100 en ingresos, este porcentaje es ganancia neta.",
                    "numerador": utilidad_neta,
                    "denominador": ingresos,
                },
                {
                    "nombre": "Rendimiento sobre Activos (ROA)",
                    "formula": "Utilidad Neta / Activo Total",
                    "valor": _safe_div(utilidad_neta, act_total),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "> 5%",
                    "interpretacion": "Rentabilidad generada por cada $1 invertido en activos.",
                    "numerador": utilidad_neta,
                    "denominador": act_total,
                },
                {
                    "nombre": "Rendimiento sobre Patrimonio (ROE)",
                    "formula": "Utilidad Neta / Patrimonio",
                    "valor": _safe_div(utilidad_neta, patrimonio),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "> 15%",
                    "interpretacion": "Rentabilidad generada para los propietarios del hotel.",
                    "numerador": utilidad_neta,
                    "denominador": patrimonio,
                },
            ]
        },

        # ── ACTIVIDAD ──────────────────────────────────────────────
        "actividad": {
            "titulo": "Razones de Actividad (Eficiencia)",
            "descripcion": "Miden qué tan eficientemente se usan los recursos del hotel.",
            "items": [
                {
                    "nombre": "Rotación de Activos Totales",
                    "formula": "Ingresos / Activo Total",
                    "valor": _safe_div(ingresos, act_total),
                    "unidad": "x",
                    "referencia": "> 0.5x",
                    "interpretacion": "Ingresos generados por cada $1 de activos totales.",
                    "numerador": ingresos,
                    "denominador": act_total,
                },
                {
                    "nombre": "Rotación de Activo Corriente",
                    "formula": "Ingresos / Activo Corriente",
                    "valor": _safe_div(ingresos, act_corr),
                    "unidad": "x",
                    "referencia": "> 1.0x",
                    "interpretacion": "Ingresos generados por cada $1 de activo corriente.",
                    "numerador": ingresos,
                    "denominador": act_corr,
                },
                {
                    "nombre": "Rotación de Cuentas por Cobrar",
                    "formula": "Ingresos / Cuentas por Cobrar",
                    "valor": _safe_div(ingresos, cxc) if cxc > 0 else None,
                    "unidad": "x",
                    "referencia": "> 6x",
                    "interpretacion": "Número de veces que se cobran las cuentas por cobrar al año.",
                    "numerador": ingresos,
                    "denominador": cxc,
                },
                {
                    "nombre": "Eficiencia de Gastos",
                    "formula": "Gastos Totales / Ingresos",
                    "valor": _safe_div(total_gastos, ingresos),
                    "unidad": "%",
                    "factor": 100,
                    "referencia": "< 60%",
                    "interpretacion": "Porcentaje de ingresos consumido por gastos operativos.",
                    "numerador": total_gastos,
                    "denominador": ingresos,
                },
            ]
        },
    }

    return razones

# ──────────────────────────────────────────────
# ANÁLISIS VERTICAL
# ──────────────────────────────────────────────

def obtener_analisis_vertical():
    """
    Análisis vertical: cada rubro como % del total de su estado.
    - Balance General: cada cuenta como % del Total Activos.
    - P&G: cada cuenta como % del Total Ingresos.
    """
    bg  = obtener_balance_general()
    pyg = obtener_perdidas_ganancias()

    total_activos  = bg['total_activos']
    total_ingresos = pyg['total_ingresos']

    def pct(val, base):
        if base == 0: return 0.0
        return round((abs(val) / abs(base)) * 100, 2)

    balance = {
        "base": total_activos,
        "secciones": {
            "Activo Corriente": {
                "total": bg['total_activo_corriente'],
                "pct":   pct(bg['total_activo_corriente'], total_activos),
                "cuentas": {cod: {"nombre": c['nombre'], "saldo": c['saldo'], "pct": pct(c['saldo'], total_activos)}
                            for cod, c in bg['activo_corriente'].items()},
            },
            "Activo No Corriente": {
                "total": bg['total_activo_no_corriente'],
                "pct":   pct(bg['total_activo_no_corriente'], total_activos),
                "cuentas": {cod: {"nombre": c['nombre'], "saldo": c['saldo'], "pct": pct(c['saldo'], total_activos)}
                            for cod, c in bg['activo_no_corriente'].items()},
            },
            "Pasivo Corriente": {
                "total": bg['total_pasivo_corriente'],
                "pct":   pct(bg['total_pasivo_corriente'], total_activos),
                "cuentas": {cod: {"nombre": c['nombre'], "saldo": c['saldo'], "pct": pct(c['saldo'], total_activos)}
                            for cod, c in bg['pasivo_corriente'].items()},
            },
            "Pasivo No Corriente": {
                "total": bg['total_pasivo_no_corriente'],
                "pct":   pct(bg['total_pasivo_no_corriente'], total_activos),
                "cuentas": {cod: {"nombre": c['nombre'], "saldo": c['saldo'], "pct": pct(c['saldo'], total_activos)}
                            for cod, c in bg['pasivo_no_corriente'].items()},
            },
            "Patrimonio": {
                "total": bg['total_patrimonio'],
                "pct":   pct(bg['total_patrimonio'], total_activos),
                "cuentas": {cod: {"nombre": c['nombre'], "saldo": c['saldo'], "pct": pct(c['saldo'], total_activos)}
                            for cod, c in bg['patrimonio'].items()},
            },
        }
    }

    def cat_pyg(cuentas, base):
        return {cod: {"nombre": c['nombre'], "monto": c['monto'], "pct": pct(c['monto'], base)}
                for cod, c in cuentas.items()}

    estado_resultados = {
        "base": total_ingresos,
        "secciones": {
            "Ingresos": {
                "total": pyg['total_ingresos'],
                "pct": 100.0,
                "cuentas": cat_pyg(pyg['ingresos'], total_ingresos),
            },
            "Costos": {
                "total": pyg['total_costos'],
                "pct":   pct(pyg['total_costos'], total_ingresos),
                "cuentas": cat_pyg(pyg['costos'], total_ingresos),
            },
            "Utilidad Bruta": {
                "total": pyg['utilidad_bruta'],
                "pct":   pct(pyg['utilidad_bruta'], total_ingresos),
                "cuentas": {},
            },
            "Gastos Administrativos": {
                "total": pyg['total_gastos_admin'],
                "pct":   pct(pyg['total_gastos_admin'], total_ingresos),
                "cuentas": cat_pyg(pyg['gastos_admin'], total_ingresos),
            },
            "Gastos de Operación": {
                "total": pyg['total_gastos_operacion'],
                "pct":   pct(pyg['total_gastos_operacion'], total_ingresos),
                "cuentas": cat_pyg(pyg['gastos_operacion'], total_ingresos),
            },
            "Utilidad Neta": {
                "total": pyg['utilidad_neta'],
                "pct":   pct(pyg['utilidad_neta'], total_ingresos),
                "cuentas": {},
            },
        }
    }

    return {"balance": balance, "estado_resultados": estado_resultados}


# ──────────────────────────────────────────────
# ANÁLISIS HORIZONTAL  (requiere 2 períodos)
# ──────────────────────────────────────────────

def obtener_analisis_horizontal(periodo_base_label="Período Base", periodo_actual_label="Período Actual"):
    """
    Análisis horizontal simplificado:
    Divide el libro diario en dos mitades cronológicas y compara.
    """
    asientos = cargar_datos()
    if len(asientos) < 2:
        return None

    mitad = len(asientos) // 2
    asientos_base   = asientos[:mitad]
    asientos_actual = asientos[mitad:]

    def saldos_periodo(lista):
        mayor = {}
        for asiento in lista:
            for partida in asiento['partidas']:
                cod = partida['codigo']
                if cod not in mayor:
                    mayor[cod] = {
                        "nombre": CUENTAS.get(cod, cod),
                        "tipo": tipo_cuenta(cod),
                        "subcategoria": SUBCATEGORIAS.get(cod, tipo_cuenta(cod)),
                        "debe": 0.0, "haber": 0.0
                    }
                mayor[cod]['debe']  += partida['debe']
                mayor[cod]['haber'] += partida['haber']
        for c in mayor.values():
            c['saldo'] = c['debe'] - c['haber']
        return mayor

    base   = saldos_periodo(asientos_base)
    actual = saldos_periodo(asientos_actual)
    todos  = set(base.keys()) | set(actual.keys())

    filas = []
    for cod in sorted(todos):
        b_saldo = abs(base.get(cod, {}).get('saldo', 0))
        a_saldo = abs(actual.get(cod, {}).get('saldo', 0))
        variacion = a_saldo - b_saldo
        pct_var   = round((variacion / b_saldo * 100), 2) if b_saldo != 0 else None
        nombre    = CUENTAS.get(cod, cod)
        sub       = SUBCATEGORIAS.get(cod, tipo_cuenta(cod))
        filas.append({
            "codigo": cod,
            "nombre": nombre,
            "subcategoria": sub,
            "base":      b_saldo,
            "actual":    a_saldo,
            "variacion": variacion,
            "pct_variacion": pct_var,
        })

    fecha_inicio = asientos[0]['fecha']    if asientos else "—"
    fecha_mitad  = asientos[mitad]['fecha'] if mitad < len(asientos) else "—"
    fecha_fin    = asientos[-1]['fecha']   if asientos else "—"

    return {
        "periodo_base_label":   f"{periodo_base_label} ({fecha_inicio} a {asientos[mitad-1]['fecha']})",
        "periodo_actual_label": f"{periodo_actual_label} ({fecha_mitad} a {fecha_fin})",
        "filas": filas,
    }
