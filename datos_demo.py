"""
datos_demo.py — Carga datos de prueba con el catálogo actualizado.
Ejecutar UNA VEZ antes de abrir la app.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from modulos.contabilidad import registrar_asiento, guardar_datos, calcular_iva

# Limpiar datos anteriores
guardar_datos([])

asientos_demo = [
    {
        "fecha": "2026-01-02",
        "descripcion": "Aportación inicial de capital en efectivo",
        "partidas": [
            {"codigo": "1101", "debe": 15000.00, "haber": 0.00},
            {"codigo": "3101", "debe": 0.00, "haber": 15000.00},
        ]
    },
    {
        "fecha": "2026-01-05",
        "descripcion": "Depósito en cuenta bancaria",
        "partidas": [
            {"codigo": "1102", "debe": 8000.00, "haber": 0.00},
            {"codigo": "1101", "debe": 0.00, "haber": 8000.00},
        ]
    },
    {
        "fecha": "2026-01-08",
        "descripcion": "Compra de suministros para habitaciones (con IVA 13%)",
        "partidas": [
            {"codigo": "1105", "debe": 1000.00, "haber": 0.00},   # suministros base
            {"codigo": "1106", "debe": 130.00,  "haber": 0.00},   # IVA crédito fiscal 13%
            {"codigo": "2101", "debe": 0.00, "haber": 1130.00},   # proveedor total
        ]
    },
    {
        "fecha": "2026-01-10",
        "descripcion": "Ingresos por hospedaje — semana 1 (con IVA)",
        "partidas": [
            {"codigo": "1101", "debe": 4520.00, "haber": 0.00},   # cobrado al cliente
            {"codigo": "4101", "debe": 0.00, "haber": 4000.00},   # ingreso base
            {"codigo": "2104", "debe": 0.00, "haber": 520.00},    # IVA débito fiscal 13%
        ]
    },
    {
        "fecha": "2026-01-12",
        "descripcion": "Ingresos por restaurante (con IVA)",
        "partidas": [
            {"codigo": "1101", "debe": 904.00,  "haber": 0.00},
            {"codigo": "4102", "debe": 0.00, "haber": 800.00},
            {"codigo": "2104", "debe": 0.00, "haber": 104.00},
        ]
    },
    {
        "fecha": "2026-01-14",
        "descripcion": "Costo de restaurante (insumos utilizados)",
        "partidas": [
            {"codigo": "5101", "debe": 350.00, "haber": 0.00},
            {"codigo": "1105", "debe": 0.00, "haber": 350.00},
        ]
    },
    {
        "fecha": "2026-01-15",
        "descripcion": "Pago de sueldos al personal",
        "partidas": [
            {"codigo": "6101", "debe": 2500.00, "haber": 0.00},
            {"codigo": "1102", "debe": 0.00, "haber": 2500.00},
        ]
    },
    {
        "fecha": "2026-01-18",
        "descripcion": "Pago de energía eléctrica",
        "partidas": [
            {"codigo": "6102", "debe": 400.00, "haber": 0.00},
            {"codigo": "1106", "debe": 52.00,  "haber": 0.00},    # IVA crédito
            {"codigo": "1101", "debe": 0.00, "haber": 452.00},
        ]
    },
    {
        "fecha": "2026-01-18",
        "descripcion": "Pago de servicio de agua",
        "partidas": [
            {"codigo": "6103", "debe": 120.00, "haber": 0.00},
            {"codigo": "1101", "debe": 0.00, "haber": 120.00},
        ]
    },
    {
        "fecha": "2026-01-19",
        "descripcion": "Pago de internet",
        "partidas": [
            {"codigo": "6104", "debe": 60.00, "haber": 0.00},
            {"codigo": "1101", "debe": 0.00, "haber": 60.00},
        ]
    },
    {
        "fecha": "2026-01-20",
        "descripcion": "Ingresos por evento corporativo (con IVA)",
        "partidas": [
            {"codigo": "1102", "debe": 5650.00, "haber": 0.00},
            {"codigo": "4104", "debe": 0.00, "haber": 5000.00},
            {"codigo": "2104", "debe": 0.00, "haber": 650.00},
        ]
    },
    {
        "fecha": "2026-01-22",
        "descripcion": "Servicio de limpieza subcontratado",
        "partidas": [
            {"codigo": "6201", "debe": 200.00, "haber": 0.00},
            {"codigo": "2101", "debe": 0.00, "haber": 200.00},
        ]
    },
    {
        "fecha": "2026-01-24",
        "descripcion": "Ingresos por lavandería",
        "partidas": [
            {"codigo": "1101", "debe": 339.00, "haber": 0.00},
            {"codigo": "4103", "debe": 0.00, "haber": 300.00},
            {"codigo": "2104", "debe": 0.00, "haber": 39.00},
        ]
    },
    {
        "fecha": "2026-01-24",
        "descripcion": "Costo de lavandería (productos e insumos)",
        "partidas": [
            {"codigo": "5102", "debe": 80.00, "haber": 0.00},
            {"codigo": "1105", "debe": 0.00, "haber": 80.00},
        ]
    },
    {
        "fecha": "2026-01-25",
        "descripcion": "Gasto de publicidad en redes sociales",
        "partidas": [
            {"codigo": "6204", "debe": 150.00, "haber": 0.00},
            {"codigo": "1102", "debe": 0.00, "haber": 150.00},
        ]
    },
    {
        "fecha": "2026-01-28",
        "descripcion": "Préstamo bancario recibido",
        "partidas": [
            {"codigo": "1102", "debe": 10000.00, "haber": 0.00},
            {"codigo": "2201", "debe": 0.00, "haber": 10000.00},
        ]
    },
]

for a in asientos_demo:
    try:
        registrar_asiento(a["fecha"], a["descripcion"], a["partidas"])
        print(f"{a['descripcion']}")
    except Exception as e:
        print(f" Error: {e}")

print("\n Datos de demo cargados correctamente.")
print("   Ahora ejecuta:  python main.py")
