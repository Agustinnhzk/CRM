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
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipo TEXT NOT NULL,
            procesador TEXT,
            ram TEXT,
            disco TEXT,
            caracteristicas TEXT,
            publicado INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Guardar equipo
# ------------------------------
def guardar_equipo(data):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO stock (equipo, procesador, ram, disco, caracteristicas, publicado)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()
    conn.close()

# ------------------------------
# Editar equipo
# ------------------------------
def editar_equipo(equipo_id, data):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE stock
        SET equipo=?, procesador=?, ram=?, disco=?, caracteristicas=?, publicado=?
        WHERE id=?
    """, (*data, equipo_id))
    conn.commit()
    conn.close()

# ------------------------------
# Eliminar equipo
# ------------------------------
def eliminar_equipo(equipo_id, refrescar_callback):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM stock WHERE id = ?", (equipo_id,))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Obtener stock
# ------------------------------
def obtener_stock():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, equipo, procesador, ram, disco, publicado FROM stock ORDER BY id DESC")
    equipos = cursor.fetchall()
    conn.close()
    return equipos

# ------------------------------
# Formulario agregar/editar
# ------------------------------
def abrir_formulario_stock(refrescar_callback, equipo=None):
    ventana = tk.Toplevel()
    ventana.title("Agregar/Editar Equipo")
    ventana.geometry("400x500")
    ventana.configure(bg="#161616")
    ventana.transient()
    ventana.grab_set()
    ventana.lift()

    tk.Label(ventana, text="Equipo:", bg="#161616", fg="#FFD700").pack(pady=5)
    entry_equipo = tk.Entry(ventana, bg="#161616", fg="#FFD700", insertbackground="#FFD700")
    entry_equipo.pack(pady=5)

    tk.Label(ventana, text="Procesador:", bg="#161616", fg="#FFD700").pack(pady=5)
    entry_procesador = tk.Entry(ventana, bg="#161616", fg="#FFD700", insertbackground="#FFD700")
    entry_procesador.pack(pady=5)

    tk.Label(ventana, text="RAM:", bg="#161616", fg="#FFD700").pack(pady=5)
    entry_ram = tk.Entry(ventana, bg="#161616", fg="#FFD700", insertbackground="#FFD700")
    entry_ram.pack(pady=5)

    tk.Label(ventana, text="Disco:", bg="#161616", fg="#FFD700").pack(pady=5)
    entry_disco = tk.Entry(ventana, bg="#161616", fg="#FFD700", insertbackground="#FFD700")
    entry_disco.pack(pady=5)

    tk.Label(ventana, text="Características:", bg="#161616", fg="#FFD700").pack(pady=5)
    entry_caracteristicas = tk.Entry(ventana, bg="#161616", fg="#FFD700", insertbackground="#FFD700")
    entry_caracteristicas.pack(pady=5)

    publicado_var = tk.IntVar()
    chk_publicado = tk.Checkbutton(ventana, text="Publicado", variable=publicado_var,
                                   bg="#161616", fg="#FFFFFF", selectcolor="#161616")
    chk_publicado.pack(pady=5)

    if equipo:
        eid, eq, proc, ram, disco, caract, publicado = equipo
        entry_equipo.insert(0, eq)
        entry_procesador.insert(0, proc)
        entry_ram.insert(0, ram)
        entry_disco.insert(0, disco)
        entry_caracteristicas.insert(0, caract)
        publicado_var.set(publicado)

    def guardar():
        eq = entry_equipo.get().strip()
        proc = entry_procesador.get().strip()
        ram = entry_ram.get().strip()
        disco = entry_disco.get().strip()
        caract = entry_caracteristicas.get().strip()
        publicado = publicado_var.get()

        if not eq:
            messagebox.showwarning("Error", "El campo Equipo es obligatorio")
            return

        if equipo:
            editar_equipo(equipo[0], (eq, proc, ram, disco, caract, publicado))
            messagebox.showinfo("Éxito", "Equipo editado correctamente")
        else:
            guardar_equipo((eq, proc, ram, disco, caract, publicado))
            messagebox.showinfo("Éxito", "Equipo agregado correctamente")

        ventana.destroy()
        refrescar_callback()

    tk.Button(ventana, text="Guardar", bg="#FFD700", fg="#161616", font=("Segoe UI", 12, "bold"),
              command=guardar).pack(pady=20)

# ------------------------------
# Ventana principal stock
# ------------------------------
def abrir_stock():
    inicializar_db()

    ventana = tk.Toplevel()
    ventana.title("Stock de Equipos")
    ventana.geometry("700x500")
    ventana.configure(bg="#161616")
    ventana.transient()
    ventana.lift()

    tk.Label(ventana, text="Stock de equipos", font=("Segoe UI", 16, "bold"),
             bg="#161616", fg="#FFD700").pack(pady=10)

    boton_agregar = tk.Button(ventana, text="+", font=("Segoe UI", 14, "bold"),
                              bg="#FFD700", fg="#161616",
                              command=lambda: abrir_formulario_stock(refrescar))
    boton_agregar.place(x=650, y=10, width=40, height=40)

    frame_contenedor = tk.Frame(ventana, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=20)

    canvas = tk.Canvas(frame_contenedor, bg="#161616")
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

    def refrescar():
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        equipos = obtener_stock()
        for equipo in equipos:
            eid, eq, proc, ram, disco, publicado = equipo

            frame_equipo = tk.Frame(scrollable_frame, bd=1, relief="solid", padx=10, pady=5,
                                    bg="#161616")
            frame_equipo.pack(fill="x", pady=5)

            tk.Label(frame_equipo, text=f"{eq} | {proc} | {ram} | {disco}",
                     anchor="w", bg="#161616", fg="#FFFFFF").pack(side="left", padx=10)

            tk.Label(frame_equipo, text="📢" if publicado else "🛑",
                     bg="#161616", fg="#FFFFFF").pack(side="left", padx=10)

            tk.Button(frame_equipo, text="📝", bg="#FFD700", fg="#161616",
                      command=lambda e=eid: abrir_equipo_para_editar(e, refrescar)).pack(side="right", padx=5)
            tk.Button(frame_equipo, text="🗑️", bg="#FFD700", fg="#161616",
                      command=lambda e=eid: eliminar_equipo(e, refrescar)).pack(side="right")

    def abrir_equipo_para_editar(equipo_id, refrescar_callback):
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM stock WHERE id=?", (equipo_id,))
        equipo_data = cursor.fetchone()
        conn.close()
        if equipo_data:
            abrir_formulario_stock(refrescar_callback, equipo=equipo_data)

    refrescar()

# ------------------------------
# Para pruebas independientes
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    abrir_stock()

# Alias para compatibilidad con main.py
abrir_notas = abrir_stock
