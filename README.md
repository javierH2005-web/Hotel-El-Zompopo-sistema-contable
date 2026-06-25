#  Sistema Contable — Hotel Los Pinos  v2.0

Sistema de contabilidad hotelera con interfaz gráfica Tkinter.
DIAZ MEJIA, JEREMY FERNANDO			DM25019
HERRERA DÍAZ, JAVIER ANTONIO			HD25004
RAMIREZ PLATERO, EDISON VLADIMIR		RP25039
VASQUEZ CORVERA, WALTER IVAN			VC25012

##  Cómo ejecutar

```bash
python3 main.py
```
Requiere Python 3.x con Tkinter (incluido en la instalación estándar).

##  Estructura

```
Hotel-sistema-contable-V2.0/
├── main.py                  # Interfaz gráfica (Tkinter)
├── modulos/
│   └── contabilidad.py      # Lógica contable + nuevas funciones
├── data/
│   └── libro_diario.json    # Datos persistentes
└── README.md
```

##  Módulos del menú

| Módulo | Descripción |
|--------|-------------|
| Libro Diario | Registro cronológico con scroll y eliminación |
| Nuevo Asiento | Formulario con calculadora IVA 13% |
| Libro Mayor | Mayorización agrupada por cuenta |
| Balanza de Comprobación | Verificación Debe = Haber |
| Balance General | Estado de situación financiera |
| Estado de P&G | Ingresos / Costos / Gastos / Resultado |
| **Asientos de Cierre** | Vista previa + ejecución automática |
| **Razones Financieras** | 14 indicadores con semáforo ✅/⚠️ |
| **Análisis Vertical** | Estructura % con barras visuales |
| **Análisis Horizontal** | Variación entre períodos con tendencia |

##  Razones Financieras incluidas

### Liquidez
- Razón Corriente
- Prueba Ácida
- Razón de Efectivo

### Solvencia / Endeudamiento
- Razón de Endeudamiento
- Apalancamiento (Deuda/Patrimonio)
- Autonomía Financiera
- Solvencia Total

### Rentabilidad
- Margen de Utilidad Bruta
- Margen de Utilidad Neta
- ROA (Rendimiento sobre Activos)
- ROE (Rendimiento sobre Patrimonio)

### Actividad
- Rotación de Activos Totales
- Rotación de Activo Corriente
- Rotación de Cuentas por Cobrar
- Eficiencia de Gastos

## Contexto
- IVA: 13% (El Salvador)
- Moneda: USD ($)
