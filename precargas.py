import tkinter as tk
from tkinter import messagebox
import sqlite3
import datetime
import calendar

DB_FILE = "crm.db"

# ------------------------------
# Inicializar DB
# ------------------------------
def inicializar_db_precargas():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS precargas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            ingreso INTEGER DEFAULT 0,
            fecha TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Guardar precarga
# ------------------------------
def guardar_precarga(data):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO precargas (codigo, ingreso, fecha)
        VALUES (?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

# ------------------------------
# Eliminar precarga
# ------------------------------
def eliminar_precarga(p_id, refrescar_callback):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM precargas WHERE id=?", (p_id,))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Obtener precargas por fecha
# ------------------------------
def obtener_precargas_por_fecha(fecha):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo, ingreso FROM precargas WHERE fecha=?", (fecha,))
    registros = cursor.fetchall()
    conn.close()
    return registros

# ------------------------------
# Obtener precargas de un mes
# ------------------------------
def obtener_precargas_mes(anio, mes):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    fecha_inicio = f"{anio}-{mes:02d}-01"
    ultimo_dia = calendar.monthrange(anio, mes)[1]
    fecha_fin = f"{anio}-{mes:02d}-{ultimo_dia}"
    cursor.execute("SELECT id, fecha, codigo, ingreso FROM precargas WHERE fecha BETWEEN ? AND ? ORDER BY fecha", (fecha_inicio, fecha_fin))
    registros = cursor.fetchall()
    conn.close()
    return registros

# ------------------------------
# Ventana para agregar precarga
# ------------------------------
def agregar_precarga(refrescar_callback):
    ventana = tk.Toplevel()
    ventana.title("Agregar Precarga")
    ventana.geometry("300x200")
    ventana.configure(bg="#161616")

    tk.Label(ventana, text="Código:", bg="#161616", fg="white", font=("Segoe UI", 12)).pack(pady=5)
    entry_codigo = tk.Entry(ventana, font=("Segoe UI", 12), bg="white", fg="black")
    entry_codigo.pack(pady=5)

    ingreso_var = tk.IntVar()
    chk_ingreso = tk.Checkbutton(ventana, text="Ingresó", variable=ingreso_var, bg="#161616", fg="#FFFFFF", selectcolor="#161616")
    chk_ingreso.pack(pady=5)

    def guardar():
        codigo = entry_codigo.get().strip()
        ingreso = ingreso_var.get()
        fecha = datetime.date.today().strftime("%Y-%m-%d")

        if not codigo:
            messagebox.showwarning("Error", "El código es obligatorio")
            return

        guardar_precarga((codigo, ingreso, fecha))
        ventana.destroy()
        refrescar_callback()

    tk.Button(ventana, text="Guardar", bg="#FFD700", fg="black", font=("Segoe UI", 12, "bold"),
              command=guardar).pack(pady=20)

# ------------------------------
# Ventana principal precargas
# ------------------------------
def abrir_precargas():
    inicializar_db_precargas()
    hoy = datetime.date.today()
    fecha_hoy = hoy.strftime("%Y-%m-%d")

    ventana = tk.Toplevel()
    ventana.title("Precargas")
    ventana.geometry("700x500")
    ventana.configure(bg="#161616")

    tk.Label(ventana, text=f"Precargas de {hoy.strftime('%A %d/%m/%Y')}", font=("Segoe UI", 14, "bold"),
             bg="#161616", fg="#FFD700").pack(pady=10)

    # Botón +
    boton_agregar = tk.Button(ventana, text="+", font=("Segoe UI", 14, "bold"),
                              bg="#FFD700", fg="black",
                              command=lambda: agregar_precarga(refrescar))
    boton_agregar.place(x=640, y=10, width=40, height=40)

    # Botón historial mensual
    boton_historial = tk.Button(ventana, text="📅 Historial", font=("Segoe UI", 12, "bold"),
                                bg="#FFD700", fg="black",
                                command=lambda: abrir_historial_mes())
    boton_historial.place(x=520, y=10, width=100, height=40)

    # Frame con scroll
    frame_contenedor = tk.Frame(ventana, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=20)

    canvas = tk.Canvas(frame_contenedor, bg="#161616", highlightthickness=0)
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#161616")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ------------------------------
    # Función refrescar lista
    # ------------------------------
    def refrescar():
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        registros = obtener_precargas_por_fecha(fecha_hoy)
        for p in registros:
            pid, codigo, ingreso = p
            frame_p = tk.Frame(scrollable_frame, bg="#161616")
            frame_p.pack(fill="x", pady=5)

            tk.Label(frame_p, text=f"{codigo} | {'✅' if ingreso else '❌'}",
                     anchor="w", font=("Segoe UI", 12), bg="#161616", fg="white").pack(side="left", padx=10)

            def editar_precarga(p_id=pid):
                nuevo_estado = messagebox.askyesno("Editar", "¿Ingresó esta precarga?")
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                cursor.execute("UPDATE precargas SET ingreso=? WHERE id=?", (1 if nuevo_estado else 0, p_id))
                conn.commit()
                conn.close()
                refrescar()

            tk.Button(frame_p, text="📝", command=editar_precarga, bg="#FFD700", fg="black").pack(side="right", padx=5)
            tk.Button(frame_p, text="🗑️", command=lambda p=pid: eliminar_precarga(p, refrescar), bg="#FFD700", fg="black").pack(side="right")

    # ------------------------------
    # Ventana historial mensual
    # ------------------------------
    def abrir_historial_mes():
        ventana_hist = tk.Toplevel()
        ventana_hist.title("Historial Mensual")
        ventana_hist.geometry("600x500")
        ventana_hist.configure(bg="#161616")

        hoy = datetime.date.today()
        anio = hoy.year
        mes = hoy.month

        registros = obtener_precargas_mes(anio, mes)

        tot_ingresos = sum([r[3] for r in registros])
        tot_no_ingresos = len(registros) - tot_ingresos

        tk.Label(ventana_hist, text=f"Historial de {hoy.strftime('%B %Y')}", font=("Segoe UI", 14, "bold"),
                 bg="#161616", fg="#FFD700").pack(pady=10)
        tk.Label(ventana_hist, text=f"Total ingresaron: {tot_ingresos} | Total no ingresaron: {tot_no_ingresos}",
                 font=("Segoe UI", 12), bg="#161616", fg="white").pack(pady=5)

        # Scroll
        frame_contenedor_h = tk.Frame(ventana_hist, bg="#161616")
        frame_contenedor_h.pack(expand=True, fill="both", padx=20, pady=20)

        canvas_h = tk.Canvas(frame_contenedor_h, bg="#161616", highlightthickness=0)
        scrollbar_h = tk.Scrollbar(frame_contenedor_h, orient="vertical", command=canvas_h.yview)
        scrollable_frame_h = tk.Frame(canvas_h, bg="#161616")

        scrollable_frame_h.bind(
            "<Configure>",
            lambda e: canvas_h.configure(scrollregion=canvas_h.bbox("all"))
        )

        canvas_h.create_window((0,0), window=scrollable_frame_h, anchor="nw")
        canvas_h.configure(yscrollcommand=scrollbar_h.set)

        canvas_h.pack(side="left", fill="both", expand=True)
        scrollbar_h.pack(side="right", fill="y")

        # Mostrar registros
        dias = {}
        for pid, fecha, codigo, ingreso in registros:
            if fecha not in dias:
                dias[fecha] = []
            dias[fecha].append((pid, codigo, ingreso))

        for fecha, items in dias.items():
            tk.Label(scrollable_frame_h, text=fecha, font=("Segoe UI", 12, "bold"),
                     bg="#161616", fg="#FFD700").pack(anchor="w", pady=(10,0))
            for pid, codigo, ingreso in items:
                frame_item = tk.Frame(scrollable_frame_h, bg="#161616")
                frame_item.pack(fill="x", pady=2)

                tk.Label(frame_item, text=f"  {codigo} | {'✅' if ingreso else '❌'}",
                         bg="#161616", fg="white", font=("Segoe UI", 11)).pack(side="left")

                def editar_hist(p_id=pid):
                    nuevo_estado = messagebox.askyesno("Editar", "¿Ingresó esta precarga?")
                    conn = sqlite3.connect(DB_FILE)
                    cursor = conn.cursor()
                    cursor.execute("UPDATE precargas SET ingreso=? WHERE id=?", (1 if nuevo_estado else 0, p_id))
                    conn.commit()
                    conn.close()
                    ventana_hist.destroy()
                    abrir_historial_mes()

                tk.Button(frame_item, text="📝", command=editar_hist, bg="#FFD700", fg="black").pack(side="right", padx=5)

    refrescar()
