import tkinter as tk
from tkinter import messagebox, PhotoImage
import sys, os
from tareas_fijas import abrir_tareas_fijas
from cliente import abrir_cliente
from agregar_editar import abrir_agregar_editar
from tareas_diarias import abrir_tareas_diarias
from precargas import abrir_precargas
from respuestas_rapidas import abrir_respuestas_rapidas
from agenda import abrir_agenda
from notas import abrir_notas

# ------------------------------
# Función temporal para los botones que todavía no están programados
# ------------------------------
def abrir_seccion(nombre):
    messagebox.showinfo("Sección", f"Has abierto la sección: {nombre}")

# ------------------------------
# Funciones para hover en botones
# ------------------------------
def hover_in(event):
    event.widget.config(bg="#E6BE00")  # Dorado más oscuro al pasar mouse

def hover_out(event):
    event.widget.config(bg="#FFD700")  # Dorado original

# ------------------------------
# Función para obtener ruta del logo según si es exe o py
# ------------------------------
def get_resource_path(filename):
    if getattr(sys, 'frozen', False):
        # Si está en .exe
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)
    return os.path.join(base_path, filename)

# ------------------------------
# Main
# ------------------------------
def main():
    root = tk.Tk()
    root.title("CRM Service Informático (Agus)")
    root.geometry("1200x700")
    root.configure(bg="#161616")

    # ------------------------------
    # Header con título + logo
    # ------------------------------
    header = tk.Frame(root, bg="#161616")
    header.pack(fill="x", pady=(20,10))

    # Logo
    try:
        logo_path = get_resource_path("logoservice.png")
        imagen_logo = PhotoImage(file=logo_path)
        label_logo = tk.Label(header, image=imagen_logo, bg="#161616")
        label_logo.pack(side="top", padx=20)
    except Exception as e:
        print("No se encontró la imagen:", e)

    # ------------------------------
    # Frame principal con botones
    # ------------------------------
    frame = tk.Frame(root, bg="#161616")
    frame.pack(expand=True, fill="both", padx=20, pady=20)

    botones = [
        "Tareas Fijas", "Ficha Cliente", "Agregar/Editar",
        "Tareas Diarias", "Precargas",
        "Respuestas Rápidas", "Agenda", "Stock"
    ]

    funciones = [
        abrir_tareas_fijas,
        abrir_cliente,
        abrir_agregar_editar,
        abrir_tareas_diarias,
        abrir_precargas,
        abrir_respuestas_rapidas,
        abrir_agenda,
        abrir_notas
    ]

    rows, cols = 2, 4
    i = 0
    for r in range(rows):
        frame.grid_rowconfigure(r, weight=1)
        for c in range(cols):
            frame.grid_columnconfigure(c, weight=1)
            b = tk.Button(
                frame,
                text=botones[i],
                font=("Segoe UI", 14, "bold"),
                bg="#FFD700",         # Dorado
                fg="white",
                activebackground="#E6BE00",  # Hover dorado más oscuro
                activeforeground="white",
                relief="flat",
                command=funciones[i]
            )
            b.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
            # Hover
            b.bind("<Enter>", hover_in)
            b.bind("<Leave>", hover_out)
            i += 1

    root.mainloop()

if __name__ == "__main__":
    main()
