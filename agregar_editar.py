import tkinter as tk
from tkinter import messagebox
import sqlite3

DB_FILE = "crm.db"

# ------------------------------
# Crear tabla si no existe
# ------------------------------
def inicializar_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            nombre TEXT NOT NULL,
            equipo TEXT,
            tipo_cliente TEXT,
            pp_enviado INTEGER DEFAULT 0,
            acepto_pp INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Guardar cliente en DB
# ------------------------------
def guardar_cliente(data):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO clientes (codigo, nombre, equipo, tipo_cliente, pp_enviado, acepto_pp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

# ------------------------------
# Editar cliente en DB
# ------------------------------
def editar_cliente(cliente_id, data):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE clientes
        SET codigo=?, nombre=?, equipo=?, tipo_cliente=?, pp_enviado=?, acepto_pp=?
        WHERE id=?
    """, (*data, cliente_id))
    conn.commit()
    conn.close()

# ------------------------------
# Eliminar cliente
# ------------------------------
def eliminar_cliente(cliente_id, refrescar_callback):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Obtener lista de clientes
# ------------------------------
def obtener_clientes():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, codigo, nombre, equipo FROM clientes ORDER BY id DESC")
    clientes = cursor.fetchall()
    conn.close()
    return clientes

# ------------------------------
# Hover botones
# ------------------------------
def hover_in(event):
    event.widget.config(bg="#E6BE00")

def hover_out(event):
    event.widget.config(bg="#FFD700")

# ------------------------------
# Ventana para agregar o editar cliente
# ------------------------------
def abrir_formulario(refrescar_callback, cliente=None):
    ventana = tk.Toplevel()
    ventana.title("Agregar/Editar Cliente")
    ventana.geometry("400x450")
    ventana.configure(bg="#161616")
    ventana.transient()
    ventana.grab_set()
    ventana.lift()

    # Etiquetas y entradas
    labels = ["Código:", "Nombre:", "Equipo:", "Tipo Cliente:"]
    entries = []
    for lbl in labels:
        tk.Label(ventana, text=lbl, font=("Segoe UI", 12), bg="#161616", fg="white").pack(pady=5)
        e = tk.Entry(ventana, font=("Segoe UI", 12))
        e.pack(pady=5)
        entries.append(e)

    entry_codigo, entry_nombre, entry_equipo, entry_tipo = entries

    # PP enviado
    pp_var = tk.IntVar()
    chk_pp = tk.Checkbutton(ventana, text="PP enviado", variable=pp_var, bg="#161616", fg="white",
                            selectcolor="#FFD700", font=("Segoe UI", 12))
    chk_pp.pack(pady=5)

    # Aceptó PP
    acepto_var = tk.IntVar()
    chk_acepto = tk.Checkbutton(ventana, text="Aceptó PP", variable=acepto_var, state="disabled",
                                bg="#161616", fg="white", selectcolor="#FFD700", font=("Segoe UI", 12))
    chk_acepto.pack(pady=5)

    def toggle_acepto():
        if pp_var.get() == 1:
            chk_acepto.config(state="normal")
        else:
            chk_acepto.config(state="disabled")
            acepto_var.set(0)

    pp_var.trace_add("write", lambda *args: toggle_acepto())

    # Rellenar si es edición
    if cliente:
        cid, codigo, nombre, equipo, tipo, pp_enviado, acepto_pp = cliente
        entry_codigo.insert(0, codigo)
        entry_nombre.insert(0, nombre)
        entry_equipo.insert(0, equipo)
        entry_tipo.insert(0, tipo)
        pp_var.set(pp_enviado)
        acepto_var.set(acepto_pp)
        toggle_acepto()

    # Botón guardar
    btn_guardar = tk.Button(ventana, text="Guardar", bg="#FFD700", fg="white",
                            font=("Segoe UI", 12, "bold"), command=lambda: guardar_cliente_form())
    btn_guardar.pack(pady=20)
    btn_guardar.bind("<Enter>", hover_in)
    btn_guardar.bind("<Leave>", hover_out)

    def guardar_cliente_form():
        codigo = entry_codigo.get().strip()
        nombre = entry_nombre.get().strip()
        equipo = entry_equipo.get().strip()
        tipo = entry_tipo.get().strip()
        pp_enviado = pp_var.get()
        acepto_pp = acepto_var.get()

        if not codigo or not nombre:
            messagebox.showwarning("Error", "Código y Nombre son obligatorios")
            return

        if cliente:
            editar_cliente(cliente[0], (codigo, nombre, equipo, tipo, pp_enviado, acepto_pp))
            messagebox.showinfo("Éxito", "Cliente editado correctamente")
        else:
            guardar_cliente((codigo, nombre, equipo, tipo, pp_enviado, acepto_pp))
            messagebox.showinfo("Éxito", "Cliente guardado correctamente")

        ventana.destroy()
        refrescar_callback()

# ------------------------------
# Ventana principal: Lista de clientes
# ------------------------------
def abrir_agregar_editar():
    inicializar_db()

    ventana = tk.Toplevel()
    ventana.title("Clientes - Agregar/Editar")
    ventana.geometry("800x600")
    ventana.configure(bg="#161616")
    ventana.transient()
    ventana.lift()

    tk.Label(ventana, text="Lista de clientes", font=("Segoe UI", 16, "bold"), bg="#161616", fg="white").pack(pady=10)

    # Botón +
    btn_agregar = tk.Button(ventana, text="+", bg="#FFD700", fg="white", font=("Segoe UI", 14, "bold"),
                            command=lambda: abrir_formulario(refrescar))
    btn_agregar.place(x=730, y=10, width=50, height=40)
    btn_agregar.bind("<Enter>", hover_in)
    btn_agregar.bind("<Leave>", hover_out)

    # Frame scrollable
    frame_contenedor = tk.Frame(ventana, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=20)

    canvas = tk.Canvas(frame_contenedor, bg="#161616")
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#161616")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0,0), window=scrollable_frame, anchor="n")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ------------------------------
    # Función refrescar
    # ------------------------------
    def refrescar():
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        clientes = obtener_clientes()
        for cliente in clientes:
            cid, codigo, nombre, equipo = cliente

            frame_cliente = tk.Frame(scrollable_frame, bg="#2C2C2C", bd=1, relief="solid")
            frame_cliente.pack(pady=10, ipadx=10, ipady=10)

            tk.Label(frame_cliente, text=f"{codigo} | {nombre} | {equipo}", font=("Segoe UI", 12),
                     bg="#2C2C2C", fg="white").pack(side="left", padx=20)

            btn_editar = tk.Button(frame_cliente, text="📝", bg="#FFD700", fg="white", font=("Segoe UI", 12, "bold"),
                                   command=lambda c=cid: abrir_cliente_para_editar(c, refrescar))
            btn_editar.pack(side="right", padx=5)
            btn_editar.bind("<Enter>", hover_in)
            btn_editar.bind("<Leave>", hover_out)

            btn_eliminar = tk.Button(frame_cliente, text="🗑️", bg="#FFD700", fg="white", font=("Segoe UI", 12, "bold"),
                                     command=lambda c=cid: eliminar_cliente(c, refrescar))
            btn_eliminar.pack(side="right", padx=5)
            btn_eliminar.bind("<Enter>", hover_in)
            btn_eliminar.bind("<Leave>", hover_out)

    # ------------------------------
    # Función abrir cliente para editar
    # ------------------------------
    def abrir_cliente_para_editar(cliente_id, refrescar_callback):
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes WHERE id=?", (cliente_id,))
        cliente_data = cursor.fetchone()
        conn.close()
        if cliente_data:
            abrir_formulario(refrescar_callback, cliente=cliente_data)

    refrescar()

# ------------------------------
# Para pruebas independientes
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    abrir_agregar_editar()
