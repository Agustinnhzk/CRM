import tkinter as tk
from tkinter import messagebox
import sqlite3

DB_FILE = "crm.db"

COLOR_BG = "#161616"
COLOR_FG = "white"
COLOR_ACCENT = "#FFD700"

# ------------------------------
# Inicializar DB
# ------------------------------
def inicializar_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS respuestas_rapidas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contenido TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Guardar nueva respuesta
# ------------------------------
def guardar_respuesta(contenido, refrescar_callback):
    if not contenido.strip():
        messagebox.showwarning("Error", "El texto no puede estar vacío")
        return
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO respuestas_rapidas (contenido) VALUES (?)", (contenido,))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Actualizar respuesta existente
# ------------------------------
def editar_respuesta(rid, nuevo_contenido, refrescar_callback):
    if not nuevo_contenido.strip():
        messagebox.showwarning("Error", "El texto no puede estar vacío")
        return
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE respuestas_rapidas SET contenido=? WHERE id=?", (nuevo_contenido, rid))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Eliminar respuesta
# ------------------------------
def eliminar_respuesta(rid, refrescar_callback):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM respuestas_rapidas WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    refrescar_callback()

# ------------------------------
# Obtener todas las respuestas
# ------------------------------
def obtener_respuestas():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, contenido FROM respuestas_rapidas ORDER BY id DESC")
    respuestas = cursor.fetchall()
    conn.close()
    return respuestas

# ------------------------------
# Copiar al portapapeles
# ------------------------------
def copiar_al_portapapeles(texto):
    root = tk.Tk()
    root.withdraw()
    root.clipboard_clear()
    root.clipboard_append(texto)
    root.update()
    root.destroy()
    messagebox.showinfo("Copiado", "¡Respuesta copiada al portapapeles!")

# ------------------------------
# Ventana para agregar o editar respuesta
# ------------------------------
def abrir_formulario(refrescar_callback, rid=None, contenido=""):
    ventana = tk.Toplevel()
    ventana.title("Agregar/Editar Respuesta")
    ventana.geometry("500x300")
    ventana.configure(bg=COLOR_BG)

    tk.Label(ventana, text="Respuesta rápida:", bg=COLOR_BG, fg=COLOR_ACCENT,
             font=("Segoe UI", 12, "bold")).pack(pady=10)

    text_input = tk.Text(ventana, height=8, width=60, wrap="word",
                         bg="white", fg="black", font=("Segoe UI", 11))
    text_input.pack(padx=20, pady=5)
    text_input.insert(tk.END, contenido)

    def guardar():
        nuevo_texto = text_input.get("1.0", tk.END).strip()
        if rid is None:
            guardar_respuesta(nuevo_texto, refrescar_callback)
        else:
            editar_respuesta(rid, nuevo_texto, refrescar_callback)
        ventana.destroy()

    tk.Button(ventana, text="Guardar", bg=COLOR_ACCENT, fg="black",
              font=("Segoe UI", 12, "bold"), command=guardar).pack(pady=10)

# ------------------------------
# Ventana principal de Respuestas Rápidas
# ------------------------------
def abrir_respuestas_rapidas():
    inicializar_db()

    ventana = tk.Toplevel()
    ventana.title("Respuestas Rápidas")
    ventana.geometry("900x500")
    ventana.configure(bg=COLOR_BG)

    # Botón + para agregar nueva respuesta
    tk.Button(ventana, text="+", font=("Segoe UI", 14, "bold"),
              bg=COLOR_ACCENT, fg="black",
              command=lambda: abrir_formulario(refrescar)).pack(pady=10, anchor="ne", padx=20)

    # Frame con scroll
    frame_contenedor = tk.Frame(ventana, bg=COLOR_BG)
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=10)

    canvas = tk.Canvas(frame_contenedor, bg=COLOR_BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg=COLOR_BG)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ------------------------------
    # Refrescar lista de respuestas
    # ------------------------------
    def refrescar():
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        respuestas = obtener_respuestas()
        for rid, contenido in respuestas:
            frame_resp = tk.Frame(scrollable_frame, bg=COLOR_BG, highlightbackground=COLOR_ACCENT, highlightthickness=1)
            frame_resp.pack(fill="x", pady=5)

            text_widget = tk.Text(frame_resp, height=3, width=70, wrap="word",
                                  bg="#1E1E1E", fg="white", font=("Segoe UI", 11))
            text_widget.insert(tk.END, contenido)
            text_widget.config(state="disabled")
            text_widget.pack(side="left", padx=5, pady=5)

            tk.Button(frame_resp, text="📋 Copiar", bg=COLOR_ACCENT, fg="black",
                      command=lambda t=contenido: copiar_al_portapapeles(t)).pack(side="right", padx=5)
            tk.Button(frame_resp, text="✏️", bg=COLOR_ACCENT, fg="black",
                      command=lambda r=rid, c=contenido: abrir_formulario(refrescar, r, c)).pack(side="right", padx=5)
            tk.Button(frame_resp, text="🗑️", bg=COLOR_ACCENT, fg="black",
                      command=lambda r=rid: eliminar_respuesta(r, refrescar)).pack(side="right", padx=5)

    refrescar()

# ------------------------------
# Para pruebas independientes
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    abrir_respuestas_rapidas()
