import tkinter as tk
from tkinter import messagebox
import sqlite3
from agregar_editar import abrir_formulario

DB_FILE = "crm.db"

# ------------------------------
# Funciones hover para botones
# ------------------------------
def hover_in(event):
    event.widget.config(bg="#E6BE00")  # Amarillo más oscuro al pasar mouse

def hover_out(event):
    event.widget.config(bg="#FFD700")  # Dorado original

# ------------------------------
# Buscar clientes en la DB
# ------------------------------
def buscar_clientes(termino):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, codigo, nombre, equipo, tipo_cliente, pp_enviado, acepto_pp
        FROM clientes
        WHERE codigo LIKE ? OR nombre LIKE ?
        ORDER BY id DESC
    """, (f"%{termino}%", f"%{termino}%"))
    resultados = cursor.fetchall()
    conn.close()
    return resultados

# ------------------------------
# Ventana Ficha Cliente
# ------------------------------
def abrir_cliente():
    ventana = tk.Toplevel()
    ventana.title("Ficha Cliente")
    ventana.geometry("1200x800")
    ventana.configure(bg="#161616")

    # ------------------------------
    # Buscador
    # ------------------------------
    tk.Label(ventana, text="Buscar cliente por código o nombre:", font=("Segoe UI", 12), bg="#161616", fg="white").pack(pady=10)
    entry_buscar = tk.Entry(ventana, font=("Segoe UI", 12))
    entry_buscar.pack(pady=5)

    btn_buscar = tk.Button(ventana, text="Buscar", font=("Segoe UI", 12), bg="#FFD700", fg="white", relief="flat")
    btn_buscar.pack(pady=5)
    btn_buscar.bind("<Enter>", hover_in)
    btn_buscar.bind("<Leave>", hover_out)

    # ------------------------------
    # Frame con scroll para resultados
    # ------------------------------
    frame_contenedor = tk.Frame(ventana, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=20)

    canvas = tk.Canvas(frame_contenedor, bg="#161616", highlightthickness=0)
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#161616")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ------------------------------
    # Mostrar resultados
    # ------------------------------
    def mostrar_resultados():
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        termino = entry_buscar.get().strip()
        resultados = buscar_clientes(termino)

        if not resultados:
            tk.Label(scrollable_frame, text="No se encontraron clientes", font=("Segoe UI", 12), bg="#161616", fg="white").pack(pady=10)
            return

        for cliente in resultados:
            cid, codigo, nombre, equipo, tipo, pp_enviado, acepto_pp = cliente

            # Frame central para centrar horizontalmente
            frame_central = tk.Frame(scrollable_frame, bg="#161616")
            frame_central.pack(fill="x", pady=15)

            frame_cliente = tk.Frame(frame_central, bd=2, relief="solid", padx=30, pady=35, bg="#1A1A1A")
            frame_cliente.pack(anchor="center")  # CENTRAR horizontal

            tk.Label(frame_cliente, text=f"Código: {codigo}", font=("Segoe UI", 12, "bold"), bg="#1A1A1A", fg="white").pack(anchor="w")
            tk.Label(frame_cliente, text=f"Nombre: {nombre}", font=("Segoe UI", 12), bg="#1A1A1A", fg="white").pack(anchor="w")
            tk.Label(frame_cliente, text=f"Equipo: {equipo}", font=("Segoe UI", 12), bg="#1A1A1A", fg="white").pack(anchor="w")
            tk.Label(frame_cliente, text=f"Tipo de cliente: {tipo}", font=("Segoe UI", 12), bg="#1A1A1A", fg="white").pack(anchor="w")
            tk.Label(frame_cliente, text=f"PP enviado: {'✅' if pp_enviado else '❌'}", font=("Segoe UI", 12), bg="#1A1A1A", fg="white").pack(anchor="w")
            tk.Label(frame_cliente, text=f"Aceptó PP: {'✅' if acepto_pp else '❌'}", font=("Segoe UI", 12), bg="#1A1A1A", fg="white").pack(anchor="w")

            btn_editar = tk.Button(frame_cliente, text="✏️ Editar", bg="#FFD700", fg="white", relief="flat",
                                   command=lambda c=cliente: abrir_formulario(lambda: mostrar_resultados(), cliente=c))
            btn_editar.pack(side="right", padx=5, pady=5)
            btn_editar.bind("<Enter>", hover_in)
            btn_editar.bind("<Leave>", hover_out)

    btn_buscar.config(command=mostrar_resultados)

    # Mostrar todos al abrir
    mostrar_resultados()

# ------------------------------
# Para pruebas independientes
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    abrir_cliente()
