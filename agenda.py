import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
import sqlite3
import calendar
from datetime import datetime

DB_FILE = "crm.db"

# ------------------------------
# Inicializar DB
# ------------------------------
def inicializar_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            evento TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Funciones DB
# ------------------------------
def agregar_evento(fecha, evento):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO agenda (fecha, evento) VALUES (?, ?)", (fecha, evento))
    conn.commit()
    conn.close()

def obtener_eventos(fecha):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, evento FROM agenda WHERE fecha = ?", (fecha,))
    eventos = cursor.fetchall()
    conn.close()
    return eventos

def editar_evento(evento_id, nuevo_texto):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE agenda SET evento=? WHERE id=?", (nuevo_texto, evento_id))
    conn.commit()
    conn.close()

def eliminar_evento(evento_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM agenda WHERE id=?", (evento_id,))
    conn.commit()
    conn.close()

# ------------------------------
# Abrir ventana de calendario
# ------------------------------
def abrir_agenda():
    inicializar_db()
    
    ventana = tk.Toplevel()
    ventana.title("Agenda")
    ventana.geometry("1300x700")
    ventana.configure(bg="#161616")

    hoy = datetime.today()
    mes = hoy.month
    año = hoy.year

    calendario_frame = tk.Frame(ventana, bg="#161616")
    calendario_frame.pack(expand=True, fill="both", padx=10, pady=10)

    info_mes = tk.Label(ventana, text="", font=("Segoe UI", 16, "bold"), bg="#161616", fg="#FFD700")
    info_mes.pack(pady=5)

    # ------------------------------
    # Función para abrir ventana de día
    # ------------------------------
    def abrir_dia(fecha_str):
        eventos = obtener_eventos(fecha_str)
        dia_ventana = tk.Toplevel()
        dia_ventana.title(f"Eventos {fecha_str}")
        dia_ventana.geometry("400x400")
        dia_ventana.configure(bg="#161616")

        scroll_frame = tk.Frame(dia_ventana, bg="#161616")
        scroll_frame.pack(expand=True, fill="both")
        canvas = tk.Canvas(scroll_frame, bg="#161616")
        scrollbar = tk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#161616")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Mostrar eventos
        for eid, evento in eventos:
            frame_evento = tk.Frame(scrollable_frame, bg="#161616")
            frame_evento.pack(fill="x", pady=5)

            tk.Label(frame_evento, text=evento, anchor="w", bg="#161616", fg="#FFD700").pack(side="left", fill="x")

            tk.Button(frame_evento, text="✏️", width=2, bg="#FFD700", fg="#161616",
                      command=lambda eid=eid, ev=evento: editar_evento_callback(eid, ev)).pack(side="left", padx=2)
            tk.Button(frame_evento, text="🗑️", width=2, bg="#FFD700", fg="#161616",
                      command=lambda eid=eid: eliminar_evento_callback(eid)).pack(side="left")

        # Botón agregar evento
        tk.Button(dia_ventana, text="+ Agregar Evento", bg="#FFD700", fg="#161616",
                  font=("Segoe UI", 12, "bold"),
                  command=lambda: agregar_evento_callback(fecha_str)).pack(pady=10)

        # Callbacks
        def agregar_evento_callback(fecha_str):
            texto = simpledialog.askstring("Nuevo evento", f"Agregar evento para {fecha_str}")
            if texto:
                agregar_evento(fecha_str, texto)
                dia_ventana.destroy()
                abrir_dia(fecha_str)

        def editar_evento_callback(eid, texto_actual):
            nuevo_texto = simpledialog.askstring("Editar evento", "Modificar evento:", initialvalue=texto_actual)
            if nuevo_texto:
                editar_evento(eid, nuevo_texto)
                dia_ventana.destroy()
                abrir_dia(fecha_str)

        def eliminar_evento_callback(eid):
            if messagebox.askyesno("Eliminar", "¿Eliminar este evento?"):
                eliminar_evento(eid)
                dia_ventana.destroy()
                abrir_dia(fecha_str)

    # ------------------------------
    # Mostrar calendario
    # ------------------------------
    def mostrar_calendario(mes, año):
        # Limpiar frame
        for widget in calendario_frame.winfo_children():
            widget.destroy()

        info_mes.config(text=f"{calendar.month_name[mes]} {año}")

        cal = calendar.Calendar()
        dias = cal.monthdatescalendar(año, mes)

        # Encabezados días
        dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        for c, dia in enumerate(dias_semana):
            tk.Label(calendario_frame, text=dia, font=("Segoe UI", 12, "bold"),
                     bg="#161616", fg="#FFD700").grid(row=0, column=c, padx=5, pady=5)

        for r, semana in enumerate(dias, start=1):
            for c, dia in enumerate(semana):
                cuadro = tk.Frame(calendario_frame, relief="raised", borderwidth=1, width=120, height=100, bg="#161616")
                cuadro.grid_propagate(False)
                cuadro.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

                tk.Label(cuadro, text=str(dia.day), anchor="nw", bg="#161616", fg="#FFD700").pack(fill="x")

                # Eventos del día
                eventos = obtener_eventos(dia.strftime("%Y-%m-%d"))
                for eid, evento in eventos:
                    frame_evento = tk.Frame(cuadro, bg="#161616")
                    frame_evento.pack(fill="x")
                    tk.Label(frame_evento, text=evento, anchor="w", bg="#161616", fg="#FFFFFF").pack(side="left", fill="x")

                # Botón agregar evento
                tk.Button(cuadro, text="+", command=lambda d=dia: abrir_dia(d.strftime("%Y-%m-%d")),
                          bg="#FFD700", fg="#161616").pack(side="bottom", fill="x")

        # Ajuste de columnas y filas
        for i in range(7):
            calendario_frame.grid_columnconfigure(i, weight=1)
        for i in range(len(dias)+1):
            calendario_frame.grid_rowconfigure(i, weight=1)

    # ------------------------------
    # Botones de navegación
    # ------------------------------
    def mes_anterior():
        nonlocal mes, año
        mes -= 1
        if mes == 0:
            mes = 12
            año -= 1
        mostrar_calendario(mes, año)

    def mes_siguiente():
        nonlocal mes, año
        mes += 1
        if mes == 13:
            mes = 1
            año += 1
        mostrar_calendario(mes, año)

    nav_frame = tk.Frame(ventana, bg="#161616")
    nav_frame.pack(pady=5)
    tk.Button(nav_frame, text="◀ Mes anterior", font=("Segoe UI", 12, "bold"),
              bg="#FFD700", fg="#161616", command=mes_anterior).pack(side="left", padx=20)
    tk.Button(nav_frame, text="Mes siguiente ▶", font=("Segoe UI", 12, "bold"),
              bg="#FFD700", fg="#161616", command=mes_siguiente).pack(side="right", padx=20)

    mostrar_calendario(mes, año)

# ------------------------------
# Para pruebas independientes
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    abrir_agenda()
    root.mainloop()
