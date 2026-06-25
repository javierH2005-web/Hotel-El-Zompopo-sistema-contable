"""
Sistema de Contabilidad Hotelera
Hotel Los Pinos — v2.0
Mejoras: Asientos de Cierre Automáticos, Scrollbar, Razones Financieras
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from modulos.contabilidad import (
    CUENTAS, SUBCATEGORIAS, IVA_TASA,
    registrar_asiento, obtener_libro_diario,
    obtener_libro_mayor, obtener_balanza,
    obtener_balance_general, obtener_perdidas_ganancias,
    eliminar_asiento,
    generar_asientos_cierre, ejecutar_cierre_contable,
    obtener_razones_financieras,
    obtener_analisis_vertical, obtener_analisis_horizontal,
)

# ── Paleta de colores ──────────────────────────────────────────────
C_FONDO      = "#1e2a38"
C_PANEL      = "#243447"
C_BOTON      = "#2e86de"
C_EXITO      = "#27ae60"
C_ERROR      = "#e74c3c"
C_TEXTO      = "#ecf0f1"
C_SUB        = "#95a5a6"
C_ACENTO     = "#f39c12"
C_PAR        = "#1e2a38"
C_IMPAR      = "#243447"
C_CIERRE     = "#8e44ad"   # morado para asientos de cierre
C_RAZONES    = "#16a085"   # verde azulado para razones


def btn_style(b, color=C_BOTON):
    b.configure(bg=color, fg="white", relief="flat",
                padx=12, pady=6, cursor="hand2",
                font=("Helvetica", 10, "bold"), bd=0)


def scrollable_frame(parent):
    """Devuelve (canvas, scroll_frame) con scrollbar vertical y rueda del ratón."""
    outer = tk.Frame(parent, bg=C_FONDO)
    outer.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    canvas = tk.Canvas(outer, bg=C_FONDO, highlightthickness=0)
    sb     = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    sf     = tk.Frame(canvas, bg=C_FONDO)

    sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=sf, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)

    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    # Soporte rueda del ratón en todas las plataformas
    def _scroll(event):
        delta = -1 * (event.delta // 120) if event.delta else (-1 if event.num == 4 else 1)
        canvas.yview_scroll(delta, "units")

    for widget in (canvas, sf):
        widget.bind("<MouseWheel>", _scroll)
        widget.bind("<Button-4>",   _scroll)
        widget.bind("<Button-5>",   _scroll)

    return canvas, sf


# ──────────────────────────────────────────────
# APP PRINCIPAL
# ──────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(" Hotel El Zompopo")
        self.geometry("1280x740")
        self.configure(bg=C_FONDO)
        self.minsize(960, 600)
        self.resizable(True, True)
        self._build_ui()

    def _build_ui(self):
        # ── Encabezado ───────────────────────────────────────────────
        hdr = tk.Frame(self, bg="#0e1a27", pady=0)
        hdr.pack(fill="x")
        # Barra de acento superior dorada
        tk.Frame(hdr, bg=C_ACENTO, height=3).pack(fill="x")
        hdr_inner = tk.Frame(hdr, bg="#0e1a27", pady=14)
        hdr_inner.pack(fill="x")
        tk.Label(hdr_inner, text="🏨  HOTEL EL ZOMPOPO ",
                 font=("Helvetica", 18, "bold"), bg="#0e1a27", fg=C_ACENTO
                 ).pack(side="left", padx=24)
        tk.Label(hdr_inner, text="Pequeño por fuera, gigante por dentro",
                 font=("Helvetica", 11), bg="#0e1a27", fg="#6d8aaa"
                 ).pack(side="left", padx=2, pady=4)
        tk.Label(hdr_inner, text=date.today().strftime("📅  %d %b %Y"),
                 font=("Helvetica", 10), bg="#0e1a27", fg="#5a7a95"
                 ).pack(side="right", padx=24)

        # ── Contenedor ───────────────────────────────────────────────
        cont = tk.Frame(self, bg=C_FONDO)
        cont.pack(fill="both", expand=True)

        # ── Sidebar ──────────────────────────────────────────────────
        sidebar = tk.Frame(cont, bg="#182433", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Separador decorativo entre header y sidebar nav
        tk.Frame(sidebar, bg=C_ACENTO, height=2).pack(fill="x")

        tk.Label(sidebar, text="NAVEGACIÓN", bg="#182433", fg="#3d5a78",
                 font=("Helvetica", 8, "bold"), pady=12).pack(fill="x", padx=16)

        self.frame_cont = tk.Frame(cont, bg=C_FONDO)
        self.frame_cont.pack(side="left", fill="both", expand=True)

        # Grupos del menú con separadores temáticos
        menu_grupos = [
            ("REGISTROS", [
                ("➕  Nuevo Asiento",             self.show_nuevo_asiento),
                ("📋  Libro Diario",             self.show_libro_diario),
                ("📚  Libro Mayor",               self.show_libro_mayor),
            ]),
            ("REPORTES", [
                ("⚖️   Balanza de Comprobación",  self.show_balanza),
                ("📊  Balance General",           self.show_balance_general),
                ("📉  Estado de P&G",             self.show_pyg),
            ]),
            ("AVANZADO", [
                ("🔒  Asientos de Cierre",        self.show_cierre),
                ("📐  Razones Financieras",       self.show_razones),
                ("📏  Análisis Vertical",         self.show_vertical),
                ("📈  Análisis Horizontal",       self.show_horizontal),
            ]),
        ]

        self._sidebar_buttons = []
        for grupo_lbl, items in menu_grupos:
            tk.Frame(sidebar, bg="#0e1a27", height=1).pack(fill="x", padx=16, pady=(8, 0))
            tk.Label(sidebar, text=grupo_lbl, bg="#182433", fg="#3d5a78",
                     font=("Helvetica", 7, "bold"), pady=4).pack(fill="x", padx=16)
            for txt, cmd in items:
                b = tk.Button(sidebar, text=txt, command=cmd,
                              bg="#182433", fg="#a8becc", relief="flat",
                              anchor="w", padx=18, pady=9,
                              font=("Helvetica", 10), cursor="hand2",
                              activebackground="#1e3248", activeforeground="white",
                              bd=0, highlightthickness=0)
                b.pack(fill="x")
                b.bind("<Enter>", lambda e, w=b: w.config(bg="#1e3248", fg="white"))
                b.bind("<Leave>", lambda e, w=b: w.config(bg="#182433", fg="#a8becc"))
                self._sidebar_buttons.append(b)

        # Versión al fondo del sidebar
        tk.Label(sidebar, text="v2.0 • Hotel Los Pinos", bg="#182433", fg="#2a3f52",
                 font=("Helvetica", 7), pady=8).pack(side="bottom", fill="x", padx=16)

        self.show_libro_diario()

    def clear(self):
        for w in self.frame_cont.winfo_children():
            w.destroy()

    def section_title(self, title, sub=""):
        f = tk.Frame(self.frame_cont, bg=C_FONDO, pady=14)
        f.pack(fill="x", padx=24)
        # Barra de acento izquierda dorada
        bar = tk.Frame(f, bg=C_ACENTO, width=4)
        bar.pack(side="left", fill="y", padx=(0, 12))
        inner = tk.Frame(f, bg=C_FONDO)
        inner.pack(side="left")
        tk.Label(inner, text=title, font=("Helvetica", 15, "bold"),
                 bg=C_FONDO, fg=C_TEXTO).pack(anchor="w")
        if sub:
            tk.Label(inner, text=sub, font=("Helvetica", 9),
                     bg=C_FONDO, fg=C_SUB).pack(anchor="w", pady=(2, 0))

    # ─── LIBRO DIARIO ──────────────────────────────────────────────
    def show_libro_diario(self):
        self.clear()
        self.section_title("📋 Libro Diario",
                           "Registro cronológico de todos los asientos contables")

        asientos = obtener_libro_diario()
        _, sf = scrollable_frame(self.frame_cont)

        if not asientos:
            tk.Label(sf, text="No hay asientos registrados todavía.",
                     bg=C_FONDO, fg=C_SUB, font=("Helvetica", 11), pady=30).pack()
            return

        for i, a in enumerate(asientos):
            bg = C_PAR if i % 2 == 0 else C_IMPAR
            card = tk.Frame(sf, bg=bg, pady=8, padx=12)
            card.pack(fill="x", pady=2)

            # Encabezado del asiento
            enc = tk.Frame(card, bg=bg)
            enc.pack(fill="x")
            tk.Label(enc, text=f"Asiento #{a['id']}  |  {a['fecha']}",
                     font=("Helvetica", 10, "bold"), bg=bg, fg=C_ACENTO).pack(side="left")
            tk.Label(enc, text=a['descripcion'],
                     font=("Helvetica", 10), bg=bg, fg=C_TEXTO).pack(side="left", padx=12)
            tk.Button(enc, text="🗑 Eliminar",
                      command=lambda aid=a['id']: self._del_asiento(aid),
                      bg=C_ERROR, fg="white", relief="flat",
                      font=("Helvetica", 8), cursor="hand2", padx=6, pady=2
                      ).pack(side="right")

            # Partidas
            for p in a['partidas']:
                nombre = CUENTAS.get(p['codigo'], p.get('nombre', p['codigo']))
                f = tk.Frame(card, bg=bg)
                f.pack(fill="x", padx=20, pady=1)
                tk.Label(f, text=f"  {p['codigo']} - {nombre}", width=35, anchor="w",
                         font=("Courier", 9), bg=bg, fg=C_TEXTO).pack(side="left")
                tk.Label(f, text=f"${p['debe']:>10.2f}" if p['debe'] else " "*14,
                         width=14, anchor="e", font=("Courier", 9), bg=bg,
                         fg="#2ecc71").pack(side="left")
                tk.Label(f, text=f"${p['haber']:>10.2f}" if p['haber'] else " "*14,
                         width=14, anchor="e", font=("Courier", 9), bg=bg,
                         fg="#e74c3c").pack(side="left")

            # Totales
            ft = tk.Frame(card, bg=bg)
            ft.pack(fill="x", padx=20, pady=(4, 0))
            tk.Label(ft, text="TOTALES", width=35, anchor="w",
                     font=("Courier", 9, "bold"), bg=bg, fg=C_SUB).pack(side="left")
            tk.Label(ft, text=f"${a['total_debe']:>10.2f}", width=14, anchor="e",
                     font=("Courier", 9, "bold"), bg=bg, fg="#2ecc71").pack(side="left")
            tk.Label(ft, text=f"${a['total_haber']:>10.2f}", width=14, anchor="e",
                     font=("Courier", 9, "bold"), bg=bg, fg="#e74c3c").pack(side="left")

    def _del_asiento(self, aid):
        if messagebox.askyesno("Confirmar", f"¿Eliminar el asiento #{aid}?"):
            eliminar_asiento(aid)
            self.show_libro_diario()

    # ─── NUEVO ASIENTO ─────────────────────────────────────────────
    def show_nuevo_asiento(self):
        self.clear()
        self.section_title("➕ Nuevo Asiento Contable",
                           "Ingresa la partida de diario con sus cargos y abonos")

        form = tk.Frame(self.frame_cont, bg=C_FONDO, padx=24)
        form.pack(fill="x")

        # Fecha + descripción
        row_top = tk.Frame(form, bg=C_FONDO)
        row_top.pack(fill="x", pady=4)
        tk.Label(row_top, text="Fecha:", bg=C_FONDO, fg=C_TEXTO,
                 font=("Helvetica", 10)).pack(side="left")
        self.e_fecha = tk.Entry(row_top, width=14, font=("Helvetica", 10),
                                bg=C_PANEL, fg=C_TEXTO, insertbackground=C_TEXTO,
                                relief="flat", bd=4)
        self.e_fecha.insert(0, date.today().strftime("%Y-%m-%d"))
        self.e_fecha.pack(side="left", padx=(6, 20))
        tk.Label(row_top, text="Descripción:", bg=C_FONDO, fg=C_TEXTO,
                 font=("Helvetica", 10)).pack(side="left")
        self.e_desc = tk.Entry(row_top, width=50, font=("Helvetica", 10),
                               bg=C_PANEL, fg=C_TEXTO, insertbackground=C_TEXTO,
                               relief="flat", bd=4)
        self.e_desc.pack(side="left", padx=6)

        # Encabezados partidas
        tk.Label(form, text="\nPartidas contables:", bg=C_FONDO, fg=C_TEXTO,
                 font=("Helvetica", 11, "bold")).pack(anchor="w", pady=(8, 4))
        enc = tk.Frame(form, bg=C_PANEL, pady=4)
        enc.pack(fill="x")
        for col, w in [("Cuenta", 30), ("Debe ($)", 14), ("Haber ($)", 14)]:
            tk.Label(enc, text=col, width=w, anchor="w",
                     font=("Helvetica", 9, "bold"), bg=C_PANEL,
                     fg=C_SUB).pack(side="left", padx=4)

        self.filas_partidas = []
        self.fp_frame = tk.Frame(form, bg=C_FONDO)
        self.fp_frame.pack(fill="x")
        self._add_row(); self._add_row()

        # Botones
        brow = tk.Frame(form, bg=C_FONDO, pady=14)
        brow.pack(fill="x")
        b1 = tk.Button(brow, text="+ Agregar Fila", command=self._add_row)
        btn_style(b1, "#7f8c8d"); b1.pack(side="left", padx=(0, 8))
        b2 = tk.Button(brow, text="💾 Guardar Asiento", command=self._save_asiento)
        btn_style(b2, C_EXITO); b2.pack(side="left")

        # Calculadora IVA
        tk.Frame(form, bg="#2a3a50", height=1).pack(fill="x", pady=(16, 8))
        iva_row = tk.Frame(form, bg=C_FONDO)
        iva_row.pack(fill="x")
        tk.Label(iva_row, text="🧮 Calculadora IVA 13%:", bg=C_FONDO, fg=C_ACENTO,
                 font=("Helvetica", 10, "bold")).pack(side="left")
        tk.Label(iva_row, text="Monto:", bg=C_FONDO, fg=C_TEXTO,
                 font=("Helvetica", 10)).pack(side="left", padx=(14, 4))
        self.iva_e = tk.Entry(iva_row, width=12, font=("Courier", 10),
                              bg=C_PANEL, fg=C_TEXTO, insertbackground=C_TEXTO,
                              relief="flat", bd=4, justify="right")
        self.iva_e.pack(side="left")
        b3 = tk.Button(iva_row, text="Calcular IVA", command=self._calc_iva)
        btn_style(b3, C_ACENTO); b3.configure(fg="#1a1a1a"); b3.pack(side="left", padx=8)
        self.lbl_iva = tk.Label(iva_row, text="", bg=C_FONDO, fg=C_ACENTO,
                                font=("Courier", 10, "bold"))
        self.lbl_iva.pack(side="left")

    def _calc_iva(self):
        from modulos.contabilidad import calcular_iva, desglosar_iva
        try:
            m = float(self.iva_e.get())
        except ValueError:
            self.lbl_iva.config(text="⚠ Número inválido", fg=C_ERROR); return
        iva = calcular_iva(m)
        total = round(m + iva, 2)
        base, iva2 = desglosar_iva(total)
        self.lbl_iva.config(
            text=f"  Base: ${m:,.2f}  IVA: ${iva:,.2f}  Total: ${total:,.2f}",
            fg=C_ACENTO)

    def _add_row(self):
        f = tk.Frame(self.fp_frame, bg=C_FONDO, pady=2)
        f.pack(fill="x")
        vc = tk.StringVar()
        opciones = [f"{c} - {n}" for c, n in CUENTAS.items()]
        combo = ttk.Combobox(f, textvariable=vc, values=opciones,
                             width=38, font=("Helvetica", 9), state="readonly")
        combo.pack(side="left", padx=4)
        vd = tk.StringVar(value="0.00")
        vh = tk.StringVar(value="0.00")
        tk.Entry(f, textvariable=vd, width=12, font=("Courier", 10),
                 bg=C_PANEL, fg="#2ecc71", insertbackground=C_TEXTO,
                 relief="flat", bd=4, justify="right").pack(side="left", padx=4)
        tk.Entry(f, textvariable=vh, width=12, font=("Courier", 10),
                 bg=C_PANEL, fg="#e74c3c", insertbackground=C_TEXTO,
                 relief="flat", bd=4, justify="right").pack(side="left", padx=4)
        tk.Button(f, text="✕", command=lambda fr=f: self._rm_row(fr),
                  bg=C_FONDO, fg=C_SUB, relief="flat",
                  cursor="hand2", font=("Helvetica", 10)).pack(side="left")
        self.filas_partidas.append((f, vc, vd, vh))

    def _rm_row(self, fr):
        self.filas_partidas = [(f, c, d, h) for f, c, d, h in self.filas_partidas if f != fr]
        fr.destroy()

    def _save_asiento(self):
        fecha = self.e_fecha.get().strip()
        desc  = self.e_desc.get().strip()
        if not fecha or not desc:
            messagebox.showerror("Error", "La fecha y descripción son obligatorias."); return
        partidas = []
        for _, vc, vd, vh in self.filas_partidas:
            cs = vc.get()
            if not cs: continue
            cod = cs.split(" - ")[0].strip()
            try:
                d = float(vd.get() or 0)
                h = float(vh.get() or 0)
            except ValueError:
                messagebox.showerror("Error", f"Valores inválidos en {cod}"); return
            if d == 0 and h == 0: continue
            partidas.append({"codigo": cod, "debe": d, "haber": h})
        if len(partidas) < 2:
            messagebox.showerror("Error", "Un asiento necesita al menos 2 partidas."); return
        try:
            registrar_asiento(fecha, desc, partidas)
            messagebox.showinfo("✅ Éxito", "Asiento registrado correctamente.")
            self.show_libro_diario()
        except ValueError as e:
            messagebox.showerror("❌ No cuadra", str(e))

    # ─── LIBRO MAYOR ───────────────────────────────────────────────
    def show_libro_mayor(self):
        self.clear()
        self.section_title("📚 Libro Mayor", "Movimientos agrupados por cuenta contable")
        mayor = obtener_libro_mayor()
        if not mayor:
            tk.Label(self.frame_cont, text="No hay datos para mayorizar.",
                     bg=C_FONDO, fg=C_SUB, font=("Helvetica", 11), pady=30).pack(); return

        _, sf = scrollable_frame(self.frame_cont)

        for cod in sorted(mayor.keys()):
            c = mayor[cod]
            card = tk.LabelFrame(sf, text=f"  {cod} — {c['nombre']}  ({c['tipo']})",
                                 bg=C_PANEL, fg=C_ACENTO,
                                 font=("Helvetica", 10, "bold"),
                                 padx=8, pady=6, relief="groove", bd=1)
            card.pack(fill="x", pady=4)
            enc = tk.Frame(card, bg=C_PANEL)
            enc.pack(fill="x")
            for col, w in [("Fecha", 14), ("Descripción", 38), ("Debe", 12), ("Haber", 12)]:
                tk.Label(enc, text=col, width=w, anchor="w",
                         font=("Helvetica", 8, "bold"), bg=C_PANEL, fg=C_SUB).pack(side="left")
            for m in c['movimientos']:
                r = tk.Frame(card, bg=C_PANEL); r.pack(fill="x")
                tk.Label(r, text=m['fecha'], width=14, anchor="w",
                         font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                tk.Label(r, text=m['descripcion'][:40], width=38, anchor="w",
                         font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                tk.Label(r, text=f"${m['debe']:.2f}" if m['debe'] else "",
                         width=12, anchor="e", font=("Courier", 9),
                         bg=C_PANEL, fg="#2ecc71").pack(side="left")
                tk.Label(r, text=f"${m['haber']:.2f}" if m['haber'] else "",
                         width=12, anchor="e", font=("Courier", 9),
                         bg=C_PANEL, fg="#e74c3c").pack(side="left")
            st = tk.Frame(card, bg=C_PANEL); st.pack(fill="x", pady=(4, 0))
            saldo = c['saldo']
            cs = "#2ecc71" if saldo >= 0 else "#e74c3c"
            tk.Label(st, text="SALDO:", width=52, anchor="e",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=C_SUB).pack(side="left")
            tk.Label(st, text=f"${abs(saldo):.2f} {'D' if saldo >= 0 else 'H'}",
                     width=14, anchor="e", font=("Courier", 9, "bold"),
                     bg=C_PANEL, fg=cs).pack(side="left")

    # ─── BALANZA ───────────────────────────────────────────────────
    def show_balanza(self):
        self.clear()
        self.section_title("⚖️  Balanza de Comprobación",
                           "Verifica que la suma de Débitos = suma de Créditos")
        bal = obtener_balanza()

        # ── Barra de resumen (FUERA del scroll, siempre visible) ──
        resumen = tk.Frame(self.frame_cont, bg="#152232", pady=10)
        resumen.pack(fill="x", padx=24, pady=(0, 4))

        lbl_txt  = "✅  BALANZA CUADRADA" if bal['cuadra'] else "❌  BALANZA NO CUADRA"
        lbl_color = C_EXITO if bal['cuadra'] else C_ERROR
        indicador = tk.Frame(resumen, bg=lbl_color, padx=14, pady=6)
        indicador.pack(side="left")
        tk.Label(indicador, text=lbl_txt,
                 font=("Helvetica", 11, "bold"), bg=lbl_color, fg="white").pack()

        stats = tk.Frame(resumen, bg="#152232"); stats.pack(side="right", padx=8)
        for etiqueta, valor, color in [
            ("Total Débitos",  f"${bal['total_debe']:,.2f}",  "#2ecc71"),
            ("Total Créditos", f"${bal['total_haber']:,.2f}", "#e74c3c"),
        ]:
            blk = tk.Frame(stats, bg="#1a2d40", padx=10, pady=4)
            blk.pack(side="left", padx=4)
            tk.Label(blk, text=etiqueta, font=("Helvetica", 7, "bold"),
                     bg="#1a2d40", fg=C_SUB).pack(anchor="w")
            tk.Label(blk, text=valor, font=("Courier", 11, "bold"),
                     bg="#1a2d40", fg=color).pack(anchor="e")

        # ── Encabezado de tabla (FUERA del scroll, fijo) ──
        enc_bar = tk.Frame(self.frame_cont, bg="#0f1c2a", pady=0)
        enc_bar.pack(fill="x", padx=24)
        enc_row = tk.Frame(enc_bar, bg="#0f1c2a", pady=7)
        enc_row.pack(fill="x", padx=4)
        COLS = [("Código",   9, "w"),
                ("Cuenta",  32, "w"),
                ("Tipo",     9, "w"),
                ("Debe ($)",     13, "e"),
                ("Haber ($)",    13, "e")]
        for col, w, anc in COLS:
            tk.Label(enc_row, text=col, width=w, anchor=anc,
                     font=("Helvetica", 9, "bold"), bg="#0f1c2a",
                     fg="#aab8c9", padx=4).pack(side="left")

        # ── Área scrollable con las filas ──
        _, sf = scrollable_frame(self.frame_cont)

        if not bal['filas']:
            tk.Label(sf, text="No hay cuentas con movimientos todavía.",
                     bg=C_FONDO, fg=C_SUB, font=("Helvetica", 11), pady=30).pack()
            return

        for i, fila in enumerate(bal['filas']):
            bg = "#1a2535" if i % 2 == 0 else "#1e2d40"

            # Fila contenedora con borde izquierdo de acento por tipo
            tipo_color = {"Activo": "#1abc9c", "Pasivo": "#e74c3c",
                          "Patrimonio": "#3498db", "Ingreso": "#f39c12",
                          "Gasto": "#e67e22"}.get(fila['tipo'], C_SUB)

            outer = tk.Frame(sf, bg=bg, pady=0)
            outer.pack(fill="x", pady=1)

            # Borde de acento izquierdo delgado
            tk.Frame(outer, bg=tipo_color, width=3).pack(side="left", fill="y")

            r = tk.Frame(outer, bg=bg, pady=5)
            r.pack(side="left", fill="x", expand=True)

            # Código
            tk.Label(r, text=fila['codigo'], width=9, anchor="w",
                     font=("Courier", 9, "bold"), bg=bg, fg=tipo_color, padx=4).pack(side="left")
            # Nombre de cuenta
            tk.Label(r, text=fila['nombre'], width=32, anchor="w",
                     font=("Courier", 9), bg=bg, fg=C_TEXTO, padx=4).pack(side="left")
            # Tipo
            badge = tk.Frame(r, bg=tipo_color, padx=4, pady=1)
            badge.pack(side="left", padx=4)
            tk.Label(badge, text=fila['tipo'], font=("Helvetica", 7, "bold"),
                     bg=tipo_color, fg="white").pack()
            # Espaciador hasta montos
            pad_w = 9 - len(fila['tipo'])  # compensar width del badge
            tk.Label(r, text="", width=max(0, pad_w), bg=bg).pack(side="left")

            # Debe
            debe_s = f"${fila['debe']:,.2f}" if fila['debe'] else "—"
            debe_c = "#2ecc71" if fila['debe'] else "#3a4a5a"
            tk.Label(r, text=debe_s, width=13, anchor="e",
                     font=("Courier", 9, "bold" if fila['debe'] else "normal"),
                     bg=bg, fg=debe_c, padx=4).pack(side="left")
            # Haber
            haber_s = f"${fila['haber']:,.2f}" if fila['haber'] else "—"
            haber_c = "#e74c3c" if fila['haber'] else "#3a4a5a"
            tk.Label(r, text=haber_s, width=13, anchor="e",
                     font=("Courier", 9, "bold" if fila['haber'] else "normal"),
                     bg=bg, fg=haber_c, padx=4).pack(side="left")

        # ── Fila de totales al final del scroll ──
        tk.Frame(sf, bg=C_ACENTO, height=2).pack(fill="x", pady=(6, 0))
        tot_row = tk.Frame(sf, bg="#152232", pady=8)
        tot_row.pack(fill="x")
        tk.Label(tot_row, text="TOTALES", width=50, anchor="e",
                 font=("Helvetica", 10, "bold"), bg="#152232", fg=C_TEXTO, padx=4).pack(side="left")
        tk.Label(tot_row, text=f"${bal['total_debe']:,.2f}", width=13, anchor="e",
                 font=("Courier", 10, "bold"), bg="#152232", fg="#2ecc71", padx=4).pack(side="left")
        tk.Label(tot_row, text=f"${bal['total_haber']:,.2f}", width=13, anchor="e",
                 font=("Courier", 10, "bold"), bg="#152232", fg="#e74c3c", padx=4).pack(side="left")

    # ─── BALANCE GENERAL ───────────────────────────────────────────
    def show_balance_general(self):
        self.clear()
        self.section_title("📊 Balance General", "Estado de situación financiera del hotel")
        bg_data = obtener_balance_general()
        _, sf = scrollable_frame(self.frame_cont)

        cols = tk.Frame(sf, bg=C_FONDO)
        cols.pack(fill="x")
        col_izq = tk.Frame(cols, bg=C_FONDO)
        col_izq.pack(side="left", fill="both", expand=True, padx=(0, 16))
        col_der = tk.Frame(cols, bg=C_FONDO)
        col_der.pack(side="left", fill="both", expand=True, padx=(16, 0))

        # Activos
        tk.Label(col_izq, text="ACTIVOS", font=("Helvetica", 12, "bold"),
                 bg=C_FONDO, fg=C_EXITO, pady=6).pack(anchor="w")
        self._bloque_balance(col_izq, "Activo Corriente",     bg_data['activo_corriente'],
                             bg_data['total_activo_corriente'],    C_EXITO)
        self._bloque_balance(col_izq, "Activo No Corriente",  bg_data['activo_no_corriente'],
                             bg_data['total_activo_no_corriente'], "#1e8449")
        tk.Frame(col_izq, bg=C_EXITO, height=2).pack(fill="x", pady=4)
        ft = tk.Frame(col_izq, bg=C_FONDO); ft.pack(fill="x")
        tk.Label(ft, text="TOTAL ACTIVOS", anchor="w",
                 font=("Helvetica", 11, "bold"), bg=C_FONDO, fg=C_EXITO).pack(side="left")
        tk.Label(ft, text=f"${bg_data['total_activos']:,.2f}",
                 font=("Helvetica", 11, "bold"), bg=C_FONDO, fg=C_EXITO).pack(side="right")

        # Pasivos
        tk.Label(col_der, text="PASIVOS", font=("Helvetica", 12, "bold"),
                 bg=C_FONDO, fg=C_ERROR, pady=6).pack(anchor="w")
        self._bloque_balance(col_der, "Pasivo Corriente",    bg_data['pasivo_corriente'],
                             bg_data['total_pasivo_corriente'],    C_ERROR)
        self._bloque_balance(col_der, "Pasivo No Corriente", bg_data['pasivo_no_corriente'],
                             bg_data['total_pasivo_no_corriente'], "#c0392b")
        fp = tk.Frame(col_der, bg=C_FONDO); fp.pack(fill="x", pady=2)
        tk.Label(fp, text="Total Pasivos", anchor="w",
                 font=("Helvetica", 10, "bold"), bg=C_FONDO, fg=C_ERROR).pack(side="left")
        tk.Label(fp, text=f"${bg_data['total_pasivos']:,.2f}",
                 font=("Helvetica", 10, "bold"), bg=C_FONDO, fg=C_ERROR).pack(side="right")

        # Patrimonio
        tk.Label(col_der, text="\nPATRIMONIO", font=("Helvetica", 12, "bold"),
                 bg=C_FONDO, fg=C_BOTON, pady=6).pack(anchor="w")
        for cod, c in sorted(bg_data['patrimonio'].items()):
            fr = tk.Frame(col_der, bg=C_FONDO); fr.pack(fill="x", pady=1)
            tk.Label(fr, text=f"  {c['nombre']}", anchor="w",
                     font=("Courier", 9), bg=C_FONDO, fg=C_TEXTO).pack(side="left")
            tk.Label(fr, text=f"${abs(c['saldo']):,.2f}",
                     font=("Courier", 9), bg=C_FONDO, fg=C_TEXTO).pack(side="right")
        u = bg_data['utilidad_ejercicio']
        cu = C_EXITO if u >= 0 else C_ERROR
        fu = tk.Frame(col_der, bg=C_FONDO); fu.pack(fill="x", pady=1)
        tk.Label(fu, text=f"  Resultado del Ejercicio {'(Utilidad)' if u>=0 else '(Pérdida)'}",
                 anchor="w", font=("Courier", 9), bg=C_FONDO, fg=cu).pack(side="left")
        tk.Label(fu, text=f"${u:,.2f}",
                 font=("Courier", 9), bg=C_FONDO, fg=cu).pack(side="right")

        tk.Frame(col_der, bg=C_BOTON, height=2).pack(fill="x", pady=4)
        fpp = tk.Frame(col_der, bg=C_FONDO); fpp.pack(fill="x")
        tk.Label(fpp, text="TOTAL PASIVO + PATRIMONIO", anchor="w",
                 font=("Helvetica", 11, "bold"), bg=C_FONDO, fg=C_BOTON).pack(side="left")
        tk.Label(fpp, text=f"${bg_data['total_pasivo_patrimonio']:,.2f}",
                 font=("Helvetica", 11, "bold"), bg=C_FONDO, fg=C_BOTON).pack(side="right")

        lbl = "✅ Balance Cuadrado" if bg_data['cuadra'] else "❌ Balance NO Cuadra"
        color = C_EXITO if bg_data['cuadra'] else C_ERROR
        tk.Label(sf, text=lbl, font=("Helvetica", 12, "bold"),
                 bg=C_FONDO, fg=color, pady=12).pack()

    def _bloque_balance(self, parent, titulo, cuentas, total, color):
        tk.Label(parent, text=f"  {titulo}", font=("Helvetica", 9, "bold"),
                 bg=C_FONDO, fg=color, pady=4).pack(anchor="w")
        for cod, c in sorted(cuentas.items()):
            f = tk.Frame(parent, bg=C_FONDO); f.pack(fill="x", pady=1)
            tk.Label(f, text=f"    {c['nombre']}", anchor="w",
                     font=("Courier", 9), bg=C_FONDO, fg=C_TEXTO).pack(side="left")
            tk.Label(f, text=f"${abs(c['saldo']):,.2f}",
                     font=("Courier", 9), bg=C_FONDO, fg=C_TEXTO).pack(side="right")
        ft = tk.Frame(parent, bg=C_FONDO); ft.pack(fill="x", pady=(2, 6))
        tk.Label(ft, text=f"    Subtotal {titulo}", anchor="w",
                 font=("Courier", 9, "bold"), bg=C_FONDO, fg=color).pack(side="left")
        tk.Label(ft, text=f"${total:,.2f}",
                 font=("Courier", 9, "bold"), bg=C_FONDO, fg=color).pack(side="right")

    # ─── P&G ───────────────────────────────────────────────────────
    def show_pyg(self):
        self.clear()
        self.section_title("📉 Estado de Pérdidas y Ganancias",
                           "Resultado del período: ingresos vs gastos")
        pyg = obtener_perdidas_ganancias()
        _, sf = scrollable_frame(self.frame_cont)

        def row(parent, txt, mnt, color, bold=False):
            f = tk.Frame(parent, bg=C_FONDO); f.pack(fill="x", pady=1)
            stl = ("Courier", 10, "bold") if bold else ("Courier", 10)
            tk.Label(f, text=f"  {txt}", width=38, anchor="w",
                     font=stl, bg=C_FONDO, fg=C_TEXTO).pack(side="left")
            tk.Label(f, text=f"${mnt:,.2f}", font=stl, bg=C_FONDO, fg=color).pack(side="right")

        def sep(parent, color=C_SUB):
            tk.Frame(parent, bg=color, height=1).pack(fill="x", pady=4)

        tk.Label(sf, text="INGRESOS", font=("Helvetica", 11, "bold"),
                 bg=C_FONDO, fg=C_EXITO, pady=8).pack(anchor="w")
        for cod, c in sorted(pyg['ingresos'].items()):
            row(sf, c['nombre'], c['monto'], C_EXITO)
        sep(sf); row(sf, "TOTAL INGRESOS", pyg['total_ingresos'], C_EXITO, True)

        tk.Label(sf, text="\nCOSTOS", font=("Helvetica", 11, "bold"),
                 bg=C_FONDO, fg="#e67e22", pady=6).pack(anchor="w")
        for cod, c in sorted(pyg['costos'].items()):
            row(sf, c['nombre'], c['monto'], "#e67e22")
        sep(sf); row(sf, "TOTAL COSTOS", pyg['total_costos'], "#e67e22", True)

        sep(sf, C_ACENTO)
        ub = pyg['utilidad_bruta']
        row(sf, "UTILIDAD BRUTA", ub, C_EXITO if ub >= 0 else C_ERROR, True)

        tk.Label(sf, text="\nGASTOS ADMINISTRATIVOS", font=("Helvetica", 11, "bold"),
                 bg=C_FONDO, fg=C_ERROR, pady=6).pack(anchor="w")
        for cod, c in sorted(pyg['gastos_admin'].items()):
            row(sf, c['nombre'], c['monto'], C_ERROR)
        row(sf, "Subtotal Gastos Adm.", pyg['total_gastos_admin'], C_ERROR, True)

        tk.Label(sf, text="\nGASTOS DE OPERACIÓN", font=("Helvetica", 11, "bold"),
                 bg=C_FONDO, fg="#c0392b", pady=6).pack(anchor="w")
        for cod, c in sorted(pyg['gastos_operacion'].items()):
            row(sf, c['nombre'], c['monto'], "#c0392b")
        row(sf, "Subtotal Gastos Oper.", pyg['total_gastos_operacion'], "#c0392b", True)

        sep(sf)
        row(sf, "TOTAL GASTOS", pyg['total_gastos'], C_ERROR, True)

        tk.Frame(sf, bg=C_ACENTO, height=2).pack(fill="x", pady=10)
        u = pyg['utilidad_neta']
        lbl = "✅ UTILIDAD NETA DEL EJERCICIO" if pyg['es_utilidad'] else "❌ PÉRDIDA NETA DEL EJERCICIO"
        cr  = C_EXITO if pyg['es_utilidad'] else C_ERROR
        res = tk.Frame(sf, bg=C_FONDO); res.pack(fill="x")
        tk.Label(res, text=lbl, anchor="w",
                 font=("Helvetica", 13, "bold"), bg=C_FONDO, fg=cr).pack(side="left")
        tk.Label(res, text=f"${abs(u):,.2f}",
                 font=("Helvetica", 13, "bold"), bg=C_FONDO, fg=cr).pack(side="right")

    # ─── ASIENTOS DE CIERRE ────────────────────────────────────────
    def show_cierre(self):
        self.clear()
        self.section_title("🔒 Asientos de Cierre Contable",
                           "Generación automática de los 4 asientos de cierre del período")

        # Panel de fecha + botones
        ctrl = tk.Frame(self.frame_cont, bg=C_FONDO, padx=24, pady=8)
        ctrl.pack(fill="x")

        tk.Label(ctrl, text="Fecha de Cierre:", bg=C_FONDO, fg=C_TEXTO,
                 font=("Helvetica", 10)).pack(side="left")
        self.cierre_fecha = tk.Entry(ctrl, width=14, font=("Helvetica", 10),
                                     bg=C_PANEL, fg=C_TEXTO, insertbackground=C_TEXTO,
                                     relief="flat", bd=4)
        self.cierre_fecha.insert(0, date.today().strftime("%Y-%m-%d"))
        self.cierre_fecha.pack(side="left", padx=(6, 20))

        btn_preview = tk.Button(ctrl, text="🔍 Vista Previa",
                                command=self._preview_cierre)
        btn_style(btn_preview, C_CIERRE); btn_preview.pack(side="left", padx=(0, 8))

        btn_exec = tk.Button(ctrl, text="✅ Ejecutar Cierre",
                             command=self._ejecutar_cierre)
        btn_style(btn_exec, C_EXITO); btn_exec.pack(side="left")

        tk.Label(ctrl, text="  ⚠ El cierre registra asientos en el Libro Diario",
                 bg=C_FONDO, fg=C_ACENTO, font=("Helvetica", 9)).pack(side="left", padx=12)

        self._preview_cierre()   # mostrar vista previa al cargar

    def _preview_cierre(self):
        # Limpiar área de previsualización
        if hasattr(self, '_cierre_canvas'):
            self._cierre_canvas.master.destroy()

        fecha = self.cierre_fecha.get().strip() or date.today().strftime("%Y-%m-%d")
        cierres = generar_asientos_cierre(fecha)

        canvas, sf = scrollable_frame(self.frame_cont)
        self._cierre_canvas = canvas

        nombres_asiento = [
            "1 — Cierre de Ingresos",
            "2 — Cierre de Costos",
            "3 — Cierre de Gastos",
            "4 — Resultado → Utilidades Retenidas",
        ]

        for i, c in enumerate(cierres):
            card = tk.LabelFrame(
                sf,
                text=f"  Asiento de Cierre #{c['numero']}  |  {c['fecha']}",
                bg="#2d1b4e", fg="#bf7fff",
                font=("Helvetica", 10, "bold"),
                padx=10, pady=8, relief="groove", bd=1)
            card.pack(fill="x", pady=6)

            tk.Label(card, text=c['descripcion'],
                     font=("Helvetica", 10), bg="#2d1b4e", fg=C_TEXTO).pack(anchor="w", pady=(0, 6))

            # Encabezados
            enc = tk.Frame(card, bg="#2d1b4e"); enc.pack(fill="x")
            for col, w in [("Cuenta", 40), ("Debe ($)", 16), ("Haber ($)", 16)]:
                tk.Label(enc, text=col, width=w, anchor="w",
                         font=("Helvetica", 8, "bold"), bg="#2d1b4e", fg=C_SUB).pack(side="left")

            for p in c['partidas']:
                nombre = CUENTAS.get(p['codigo'], p['codigo'])
                r = tk.Frame(card, bg="#2d1b4e"); r.pack(fill="x", pady=1)
                tk.Label(r, text=f"  {p['codigo']} - {nombre}", width=40, anchor="w",
                         font=("Courier", 9), bg="#2d1b4e", fg=C_TEXTO).pack(side="left")
                tk.Label(r,
                         text=f"${p['debe']:>12.2f}" if p['debe'] else " "*16,
                         width=16, anchor="e", font=("Courier", 9),
                         bg="#2d1b4e", fg="#2ecc71").pack(side="left")
                tk.Label(r,
                         text=f"${p['haber']:>12.2f}" if p['haber'] else " "*16,
                         width=16, anchor="e", font=("Courier", 9),
                         bg="#2d1b4e", fg="#e74c3c").pack(side="left")

            ft = tk.Frame(card, bg="#2d1b4e"); ft.pack(fill="x", pady=(6, 0))
            tk.Label(ft, text="TOTAL", width=40, anchor="e",
                     font=("Courier", 9, "bold"), bg="#2d1b4e", fg=C_SUB).pack(side="left")
            tk.Label(ft, text=f"${c['total']:>12.2f}", width=16, anchor="e",
                     font=("Courier", 9, "bold"), bg="#2d1b4e", fg="#bf7fff").pack(side="left")
            tk.Label(ft, text=f"${c['total']:>12.2f}", width=16, anchor="e",
                     font=("Courier", 9, "bold"), bg="#2d1b4e", fg="#bf7fff").pack(side="left")

    def _ejecutar_cierre(self):
        fecha = self.cierre_fecha.get().strip() or date.today().strftime("%Y-%m-%d")
        ok = messagebox.askyesno(
            "Confirmar Cierre",
            f"¿Registrar los 4 asientos de cierre con fecha {fecha}?\n\n"
            "Esta acción agregará los asientos al Libro Diario.")
        if not ok: return
        try:
            registrados = ejecutar_cierre_contable(fecha)
            messagebox.showinfo("✅ Cierre Ejecutado",
                                f"Se registraron {len(registrados)} asientos de cierre exitosamente.")
            self.show_libro_diario()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ─── RAZONES FINANCIERAS ───────────────────────────────────────
    def show_razones(self):
        self.clear()
        self.section_title("📐 Razones Financieras",
                           "Indicadores de liquidez, solvencia, rentabilidad y actividad")
        razones = obtener_razones_financieras()
        _, sf = scrollable_frame(self.frame_cont)

        colores_grupo = {
            "liquidez":    "#1abc9c",
            "solvencia":   "#e67e22",
            "rentabilidad":"#9b59b6",
            "actividad":   "#3498db",
        }

        for grupo_key, grupo in razones.items():
            color = colores_grupo.get(grupo_key, C_ACENTO)

            group_frame = tk.LabelFrame(
                sf, text=f"  {grupo['titulo']}",
                bg=C_PANEL, fg=color,
                font=("Helvetica", 11, "bold"),
                padx=12, pady=8, relief="groove", bd=1)
            group_frame.pack(fill="x", pady=8)

            tk.Label(group_frame, text=grupo['descripcion'],
                     font=("Helvetica", 9, "italic"), bg=C_PANEL, fg=C_SUB).pack(anchor="w")

            # Encabezado de tabla
            enc = tk.Frame(group_frame, bg=C_PANEL, pady=4); enc.pack(fill="x")
            for col, w in [("Razón", 34), ("Fórmula", 36), ("Valor", 12), ("Ref.", 10), ("Estado", 8)]:
                tk.Label(enc, text=col, width=w, anchor="w",
                         font=("Helvetica", 8, "bold"), bg=C_PANEL, fg=C_SUB).pack(side="left")

            for j, item in enumerate(grupo['items']):
                bg2 = "#1c2e40" if j % 2 == 0 else C_PANEL
                row = tk.Frame(group_frame, bg=bg2, pady=4); row.pack(fill="x")

                valor = item.get('valor')
                factor = item.get('factor', 1)
                unidad = item.get('unidad', 'x')

                if valor is None:
                    val_str   = "N/D"
                    val_color = C_SUB
                    estado    = "—"
                    est_color = C_SUB
                elif unidad == "%":
                    val_str   = f"{valor * factor:.1f}%"
                    val_color = C_TEXTO
                    # Evaluar estado según referencia
                    ref_num = _parse_ref(item.get('referencia', ''))
                    if ref_num is not None:
                        actual_pct = valor * factor
                        if '>' in item.get('referencia', ''):
                            ok = actual_pct > ref_num
                        else:
                            ok = actual_pct < ref_num
                        estado    = "✅" if ok else "⚠️"
                        est_color = C_EXITO if ok else C_ACENTO
                    else:
                        estado = "—"; est_color = C_SUB
                else:
                    val_str   = f"{valor:.2f}x"
                    val_color = C_TEXTO
                    ref_num = _parse_ref(item.get('referencia', ''))
                    if ref_num is not None:
                        if '>' in item.get('referencia', ''):
                            ok = valor > ref_num
                        else:
                            ok = valor < ref_num
                        estado    = "✅" if ok else "⚠️"
                        est_color = C_EXITO if ok else C_ACENTO
                    else:
                        estado = "—"; est_color = C_SUB

                tk.Label(row, text=item['nombre'], width=34, anchor="w",
                         font=("Helvetica", 9, "bold"), bg=bg2, fg=color).pack(side="left")
                tk.Label(row, text=item['formula'], width=36, anchor="w",
                         font=("Courier", 8), bg=bg2, fg=C_SUB).pack(side="left")
                tk.Label(row, text=val_str, width=12, anchor="e",
                         font=("Courier", 10, "bold"), bg=bg2, fg=val_color).pack(side="left")
                tk.Label(row, text=item.get('referencia', ''), width=10, anchor="w",
                         font=("Courier", 8), bg=bg2, fg=C_SUB).pack(side="left")
                tk.Label(row, text=estado, width=8, anchor="center",
                         font=("Helvetica", 10), bg=bg2, fg=est_color).pack(side="left")

                # Interpretación
                interp = tk.Frame(group_frame, bg=bg2); interp.pack(fill="x")
                tk.Label(interp, text=f"    ↳ {item['interpretacion']}",
                         anchor="w", font=("Helvetica", 8, "italic"),
                         bg=bg2, fg="#7f9ab8").pack(side="left")

    # ─── ANÁLISIS VERTICAL ─────────────────────────────────────────
    def show_vertical(self):
        self.clear()
        self.section_title("📏 Análisis Vertical",
                           "Estructura porcentual de los estados financieros")
        data = obtener_analisis_vertical()
        _, sf = scrollable_frame(self.frame_cont)

        # — Balance General —
        tk.Label(sf, text="BALANCE GENERAL — Base: Total Activos",
                 font=("Helvetica", 12, "bold"), bg=C_FONDO, fg=C_TEXTO, pady=8).pack(anchor="w")
        tk.Label(sf, text=f"  Total Activos: ${data['balance']['base']:,.2f}",
                 font=("Helvetica", 10), bg=C_FONDO, fg=C_ACENTO).pack(anchor="w")

        colores_sec = {
            "Activo Corriente": "#1abc9c", "Activo No Corriente": "#16a085",
            "Pasivo Corriente": "#e74c3c", "Pasivo No Corriente": "#c0392b",
            "Patrimonio": "#3498db",
        }

        for sec_nombre, sec in data['balance']['secciones'].items():
            color = colores_sec.get(sec_nombre, C_ACENTO)
            lf = tk.LabelFrame(sf, text=f"  {sec_nombre}  ({sec['pct']:.1f}%)",
                               bg=C_PANEL, fg=color,
                               font=("Helvetica", 10, "bold"),
                               padx=8, pady=6, relief="groove", bd=1)
            lf.pack(fill="x", pady=4)

            # Barra visual de porcentaje
            bar_row = tk.Frame(lf, bg=C_PANEL); bar_row.pack(fill="x", pady=(0, 4))
            bar_bg  = tk.Frame(bar_row, bg="#1a2535", height=6); bar_bg.pack(fill="x")
            pct_w   = max(1, int(sec['pct']))
            bar_fill = tk.Frame(bar_bg, bg=color, height=6, width=pct_w * 4)
            bar_fill.place(x=0, y=0)

            enc = tk.Frame(lf, bg=C_PANEL); enc.pack(fill="x")
            for col, w in [("Cuenta", 36), ("Saldo ($)", 14), ("% del Total", 12)]:
                tk.Label(enc, text=col, width=w, anchor="w",
                         font=("Helvetica", 8, "bold"), bg=C_PANEL, fg=C_SUB).pack(side="left")

            for cod, c in sorted(sec['cuentas'].items()):
                r = tk.Frame(lf, bg=C_PANEL); r.pack(fill="x", pady=1)
                tk.Label(r, text=f"  {cod} - {c['nombre']}", width=36, anchor="w",
                         font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                tk.Label(r, text=f"${abs(c['saldo']):,.2f}", width=14, anchor="e",
                         font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                tk.Label(r, text=f"{c['pct']:.1f}%", width=12, anchor="e",
                         font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")

            ft = tk.Frame(lf, bg=C_PANEL); ft.pack(fill="x", pady=(4, 0))
            tk.Label(ft, text="  SUBTOTAL", width=36, anchor="w",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")
            tk.Label(ft, text=f"${sec['total']:,.2f}", width=14, anchor="e",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")
            tk.Label(ft, text=f"{sec['pct']:.1f}%", width=12, anchor="e",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")

        # — Estado de Resultados —
        tk.Frame(sf, bg=C_ACENTO, height=2).pack(fill="x", pady=12)
        tk.Label(sf, text="ESTADO DE RESULTADOS — Base: Total Ingresos",
                 font=("Helvetica", 12, "bold"), bg=C_FONDO, fg=C_TEXTO, pady=8).pack(anchor="w")
        tk.Label(sf, text=f"  Total Ingresos: ${data['estado_resultados']['base']:,.2f}",
                 font=("Helvetica", 10), bg=C_FONDO, fg=C_ACENTO).pack(anchor="w")

        colores_er = {
            "Ingresos": "#1abc9c", "Costos": "#e67e22",
            "Utilidad Bruta": "#f39c12", "Gastos Administrativos": "#e74c3c",
            "Gastos de Operación": "#c0392b", "Utilidad Neta": "#9b59b6",
        }

        for sec_nombre, sec in data['estado_resultados']['secciones'].items():
            color = colores_er.get(sec_nombre, C_TEXTO)
            lf = tk.LabelFrame(sf, text=f"  {sec_nombre}  ({sec['pct']:.1f}%)",
                               bg=C_PANEL, fg=color,
                               font=("Helvetica", 10, "bold"),
                               padx=8, pady=6, relief="groove", bd=1)
            lf.pack(fill="x", pady=4)

            if sec['cuentas']:
                enc = tk.Frame(lf, bg=C_PANEL); enc.pack(fill="x")
                for col, w in [("Cuenta", 36), ("Monto ($)", 14), ("% Ingresos", 12)]:
                    tk.Label(enc, text=col, width=w, anchor="w",
                             font=("Helvetica", 8, "bold"), bg=C_PANEL, fg=C_SUB).pack(side="left")
                for cod, c in sorted(sec['cuentas'].items()):
                    r = tk.Frame(lf, bg=C_PANEL); r.pack(fill="x", pady=1)
                    tk.Label(r, text=f"  {cod} - {c['nombre']}", width=36, anchor="w",
                             font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                    tk.Label(r, text=f"${c['monto']:,.2f}", width=14, anchor="e",
                             font=("Courier", 9), bg=C_PANEL, fg=C_TEXTO).pack(side="left")
                    tk.Label(r, text=f"{c['pct']:.1f}%", width=12, anchor="e",
                             font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")

            ft = tk.Frame(lf, bg=C_PANEL); ft.pack(fill="x", pady=(4, 0))
            tk.Label(ft, text="  TOTAL", width=36, anchor="w",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")
            tk.Label(ft, text=f"${sec['total']:,.2f}", width=14, anchor="e",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")
            tk.Label(ft, text=f"{sec['pct']:.1f}%", width=12, anchor="e",
                     font=("Courier", 9, "bold"), bg=C_PANEL, fg=color).pack(side="left")

    # ─── ANÁLISIS HORIZONTAL ───────────────────────────────────────
    def show_horizontal(self):
        self.clear()
        self.section_title("📈 Análisis Horizontal",
                           "Variación de cuentas entre dos períodos cronológicos")
        data = obtener_analisis_horizontal("1er Período", "2do Período")
        if data is None:
            tk.Label(self.frame_cont, text="Se necesitan al menos 2 asientos para el análisis horizontal.",
                     bg=C_FONDO, fg=C_SUB, font=("Helvetica", 11), pady=30).pack(); return

        _, sf = scrollable_frame(self.frame_cont)

        # Encabezado con etiquetas de período
        info = tk.Frame(sf, bg=C_PANEL, padx=12, pady=8)
        info.pack(fill="x", pady=(0, 8))
        tk.Label(info, text=f"📆 {data['periodo_base_label']}",
                 font=("Helvetica", 10), bg=C_PANEL, fg="#3498db").pack(anchor="w")
        tk.Label(info, text=f"📆 {data['periodo_actual_label']}",
                 font=("Helvetica", 10), bg=C_PANEL, fg="#1abc9c").pack(anchor="w")

        # Encabezado de tabla
        enc_row = tk.Frame(sf, bg="#152232", pady=6); enc_row.pack(fill="x")
        for col, w in [("Cód", 6), ("Cuenta", 28), ("Categoría", 18),
                       ("Base ($)", 14), ("Actual ($)", 14),
                       ("Variación ($)", 14), ("Var %", 10), ("Tend.", 6)]:
            tk.Label(enc_row, text=col, width=w, anchor="w",
                     font=("Helvetica", 8, "bold"), bg="#152232", fg=C_SUB).pack(side="left")

        for i, fila in enumerate(data['filas']):
            bg2 = C_PAR if i % 2 == 0 else C_IMPAR
            r = tk.Frame(sf, bg=bg2, pady=3); r.pack(fill="x")
            var    = fila['variacion']
            pct    = fila['pct_variacion']
            tend   = "↑" if var > 0 else ("↓" if var < 0 else "→")
            c_var  = "#2ecc71" if var >= 0 else "#e74c3c"
            pct_s  = f"{pct:+.1f}%" if pct is not None else "N/A"

            for val, w, col_ in [
                (fila['codigo'], 6, C_SUB),
                (fila['nombre'][:26], 28, C_TEXTO),
                (fila['subcategoria'][:16], 18, C_SUB),
            ]:
                tk.Label(r, text=val, width=w, anchor="w",
                         font=("Courier", 9), bg=bg2, fg=col_).pack(side="left")
            tk.Label(r, text=f"${fila['base']:,.2f}", width=14, anchor="e",
                     font=("Courier", 9), bg=bg2, fg="#3498db").pack(side="left")
            tk.Label(r, text=f"${fila['actual']:,.2f}", width=14, anchor="e",
                     font=("Courier", 9), bg=bg2, fg="#1abc9c").pack(side="left")
            tk.Label(r, text=f"${var:+,.2f}", width=14, anchor="e",
                     font=("Courier", 9, "bold"), bg=bg2, fg=c_var).pack(side="left")
            tk.Label(r, text=pct_s, width=10, anchor="e",
                     font=("Courier", 9), bg=bg2, fg=c_var).pack(side="left")
            tk.Label(r, text=tend, width=6, anchor="center",
                     font=("Helvetica", 10, "bold"), bg=bg2, fg=c_var).pack(side="left")


def _parse_ref(ref_str):
    """Extrae el número de una referencia como '> 1.5' o '< 50%'."""
    try:
        clean = ref_str.replace(">", "").replace("<", "").replace("%", "").replace("x", "").strip()
        return float(clean)
    except Exception:
        return None


if __name__ == "__main__":
    app = App()
    app.mainloop()
