# ──────────────────────────────────────────────────────────────
# IMPORTACIONES ESTÁNDAR
# ──────────────────────────────────────────────────────────────
import os
import csv
import json
import shutil
import hashlib
from datetime import datetime
from tkinter import filedialog

# ──────────────────────────────────────────────────────────────
# IMPORTACIONES DE TERCEROS
# ──────────────────────────────────────────────────────────────
from PIL import Image, ImageTk

# ──────────────────────────────────────────────────────────────
# IMPORTACIONES DE TKINTER
# ──────────────────────────────────────────────────────────────
import tkinter as tk
from tkinter import ttk, messagebox

# ──────────────────────────────────────────────────────────────
# IMPORTACIONES DEL MÓDULO PROPIO: masaje
# ──────────────────────────────────────────────────────────────
from masaje import (
    mostrar_historial_str,
    agregar_masajista_gui,
    agregar_manager_gui,
    agregar_tiempo_masaje_gui,
    agregar_precio_masaje_gui,
    agregar_facial_gui,
    agregar_salario_gui,
    agregar_domicilio_gui,
    registrar_servicio_gui,
    restaurar_masajista_desde_papelera_gui,
    reporte_ganancias_masajista_gui,
    calcular_salarios,
    editar_masajista_gui,
    eliminar_masajista_gui,
    session,
    Salario,
    Usuario,
    Masajista,
    Manager,
    TiempoMasaje,
    Facial,
    Domicilio,
    Papelera,
    PrecioMasaje,
    Masaje,
    MasajistaEspecial,
)

# --- Utilidad para redimensionar iconos ---
def resize_icon(path, size=(16, 16)):
    img = Image.open(path)
    img = img.resize(size, Image.LANCZOS)
    return ImageTk.PhotoImage(img)
import hashlib

def ventana_ganancias_por_masajista():
    win = tk.Toplevel(root)
    win.title("Ganancias por Masajista (Filtrado por Fecha)")
    win.geometry("600x500")

    frame_filtros = tk.Frame(win)
    frame_filtros.pack(fill="x", padx=10, pady=5)
    tk.Label(frame_filtros, text="Desde (YYYY-MM-DD):").pack(side="left")
    entry_desde = tk.Entry(frame_filtros, width=12)
    entry_desde.pack(side="left", padx=5)
    tk.Label(frame_filtros, text="Hasta (YYYY-MM-DD):").pack(side="left")
    entry_hasta = tk.Entry(frame_filtros, width=12)
    entry_hasta.pack(side="left", padx=5)
    entry_desde.insert(0, datetime.now().replace(day=1).strftime("%Y-%m-%d"))
    entry_hasta.insert(0, datetime.now().strftime("%Y-%m-%d"))

    text = tk.Text(win, width=60, height=20)
    text.pack(fill="both", expand=True, padx=10, pady=5)

    def aplicar_filtro():
        text.delete("1.0", tk.END)
        try:
            desde = datetime.strptime(entry_desde.get(), "%Y-%m-%d").date()
            hasta = datetime.strptime(entry_hasta.get(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Error", "Fechas inválidas.")
            return

        masajistas = session.query(Masajista).all()
        for m in masajistas:
            masajes = session.query(Masaje).filter(
                Masaje.masajista_id == m.id,
                Masaje.fecha >= desde,
                Masaje.fecha <= hasta
            ).all()
            total = 0
            for msj in masajes:
                if msj.tipo_servicio == "masaje":
                    precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=msj.tiempo_id).first()
                    precio_servicio = precio_obj.precio if precio_obj else 0
                else:
                    precio_servicio = msj.facial.precio if msj.facial else 0
                porcentaje_masajista = m.salario.porcentaje if m.salario else 0
                resultado = calcular_salarios(
                    precio_servicio=precio_servicio,
                    porcentaje_manager=msj.manager.porcentaje if msj.manager else 0,
                    porcentaje_masajista=porcentaje_masajista,
                    tiempo_minutos=msj.tiempo.minutos if msj.tiempo else 0,
                    precio_domicilio=msj.precio_domicilio,
                    tipo_servicio=msj.tipo_servicio,
                    nombre_masajista=m.nombre,
                    nombre_manager=msj.manager.nombre if msj.manager else ""
                )
                total += resultado['comision_masajista']
            text.insert(tk.END, f"{m.nombre}: ${total:.2f}\n")

    tk.Button(frame_filtros, text="Aplicar Filtro", command=aplicar_filtro).pack(side="left", padx=10)
    aplicar_filtro()


def ventana_historial_filtrado():
    win = tk.Toplevel(root)
    win.title("Historial de Servicios (Filtrado Avanzado)")
    win.geometry("1200x700")

    # --- Selección de columnas ---
    columnas_disponibles = [
        ("fecha", "Fecha"),
        ("hora", "Hora"),
        ("tipo", "Tipo"),
        ("masajista", "Masajista"),
        ("manager", "Manager"),
        ("precio", "Precio"),
        ("casa", "Casa"),
        ("geder", "Geder"),
        ("manager_gan", "Ganancia Manager"),
        ("masajista_gan", "Ganancia Masajista"),
    ]
    columnas_vars = {col: tk.BooleanVar(value=True) for col, _ in columnas_disponibles}

    def actualizar_columnas():
        cols = [col for col, _ in columnas_disponibles if columnas_vars[col].get()]
        tree["displaycolumns"] = cols

    frame_columnas = tk.LabelFrame(win, text="Mostrar columnas")
    frame_columnas.pack(side="top", fill="x", padx=10, pady=2)
    for col, label in columnas_disponibles:
        cb = tk.Checkbutton(frame_columnas, text=label, variable=columnas_vars[col], command=actualizar_columnas)
        cb.pack(side="left")

    # Frame principal con dos columnas
    frame_principal = tk.Frame(win)
    frame_principal.pack(fill="both", expand=True)

    # --- Filtros a la izquierda ---
    frame_filtros = tk.LabelFrame(frame_principal, text="Filtros")
    frame_filtros.pack(side="left", fill="y", padx=10, pady=10)

    tk.Label(frame_filtros, text="Desde (YYYY-MM-DD):").pack(anchor="w")
    entry_desde = tk.Entry(frame_filtros, width=15)
    entry_desde.pack(anchor="w", pady=2)
    tk.Label(frame_filtros, text="Hasta (YYYY-MM-DD):").pack(anchor="w")
    entry_hasta = tk.Entry(frame_filtros, width=15)
    entry_hasta.pack(anchor="w", pady=2)
    entry_desde.insert(0, datetime.now().replace(day=1).strftime("%Y-%m-%d"))
    entry_hasta.insert(0, datetime.now().strftime("%Y-%m-%d"))

    tk.Label(frame_filtros, text="Tipo:").pack(anchor="w")
    tipo_var = tk.StringVar()
    combo_tipo = ttk.Combobox(frame_filtros, textvariable=tipo_var, state="readonly", width=13)
    combo_tipo['values'] = ["", "masaje", "facial"]
    combo_tipo.pack(anchor="w", pady=2)

    tk.Label(frame_filtros, text="Masajista:").pack(anchor="w")
    masajistas = session.query(Masajista).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(frame_filtros, textvariable=masajista_var, state="readonly", width=18)
    combo_masajista['values'] = [""] + [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack(anchor="w", pady=2)

    tk.Label(frame_filtros, text="Facial:").pack(anchor="w")
    faciales = session.query(Facial).all()
    facial_var = tk.StringVar()
    combo_facial = ttk.Combobox(frame_filtros, textvariable=facial_var, state="readonly", width=18)
    combo_facial['values'] = [""] + [f"{f.id} - {f.nombre}" for f in faciales]
    combo_facial.pack(anchor="w", pady=2)

    tk.Label(frame_filtros, text="Domicilio:").pack(anchor="w")
    domicilios = session.query(Domicilio).all()
    domicilio_var = tk.StringVar()
    combo_domicilio = ttk.Combobox(frame_filtros, textvariable=domicilio_var, state="readonly", width=18)
    combo_domicilio['values'] = [""] + [f"{d.id} - {d.descripcion}" for d in domicilios]
    combo_domicilio.pack(anchor="w", pady=2)

    tk.Label(frame_filtros, text="Manager:").pack(anchor="w")
    managers = session.query(Manager).all()
    manager_var = tk.StringVar()
    combo_manager = ttk.Combobox(frame_filtros, textvariable=manager_var, state="readonly", width=18)
    combo_manager['values'] = [""] + [f"{m.id} - {m.nombre}" for m in managers]
    combo_manager.pack(anchor="w", pady=2)

    tk.Button(frame_filtros, text="Aplicar Filtro", command=lambda: aplicar_filtro()).pack(fill="x", pady=8)
    tk.Button(frame_filtros, text="Exportar a CSV", command=lambda: exportar_csv()).pack(fill="x", pady=2)

    # --- Tabla y resumen a la derecha ---
    frame_derecha = tk.Frame(frame_principal)
    frame_derecha.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    columns = [col for col, _ in columnas_disponibles]
    tree = ttk.Treeview(frame_derecha, columns=columns, show="headings", height=15)
    for col, label in columnas_disponibles:
        tree.heading(col, text=label)
        tree.column(col, width=180)
    tree.pack(side="top", fill="both", expand=True)

    scroll_x = ttk.Scrollbar(frame_derecha, orient="horizontal", command=tree.xview)
    tree.configure(xscrollcommand=scroll_x.set)
    scroll_x.pack(side="top", fill="x")

    resumen = tk.Text(frame_derecha, height=10, width=100)
    resumen.pack(fill="x", pady=5)

    def exportar_csv():
        cols = [col for col, _ in columnas_disponibles if columnas_vars[col].get()]
        file_path = filedialog.asksaveasfilename(
            parent=win,  # <-- Esto asegura que el diálogo se asocie a la ventana correcta
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not file_path:
            return
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([dict(columnas_disponibles)[col] for col in cols])
            for row_id in tree.get_children():
                values = tree.item(row_id)["values"]
                # Solo exporta los valores de las columnas seleccionadas
                export_values = [values[columns.index(col)] for col in cols]
                writer.writerow(export_values)
        messagebox.showinfo("Exportar", "Datos exportados correctamente.", parent=win)

    def aplicar_filtro():
        tree.delete(*tree.get_children())
        resumen.delete("1.0", tk.END)
        try:
            desde = datetime.strptime(entry_desde.get(), "%Y-%m-%d").date()
            hasta = datetime.strptime(entry_hasta.get(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Error", "Fechas inválidas.")
            return

        tipo_filtro = tipo_var.get()
        masajista_id = int(masajista_var.get().split(" - ")[0]) if masajista_var.get() else None
        manager_id = int(manager_var.get().split(" - ")[0]) if manager_var.get() else None
        facial_id = int(facial_var.get().split(" - ")[0]) if facial_var.get() else None
        domicilio_id = int(domicilio_var.get().split(" - ")[0]) if domicilio_var.get() else None

        query = session.query(Masaje).filter(Masaje.fecha >= desde, Masaje.fecha <= hasta)
        if tipo_filtro:
            query = query.filter(Masaje.tipo_servicio == tipo_filtro)
        if masajista_id:
            query = query.filter(Masaje.masajista_id == masajista_id)
        if manager_id:
            query = query.filter(Masaje.manager_id == manager_id)
        if facial_id:
            query = query.filter(Masaje.facial_id == facial_id)
        if domicilio_id:
            query = query.filter(Masaje.domicilio_id == domicilio_id)
        masajes = query.order_by(Masaje.fecha, Masaje.hora).all()

        total_casa = total_geder = total_manager = total_masajista = 0

        for m in masajes:
            fecha = m.fecha.strftime("%Y-%m-%d")
            hora = m.hora.strftime("%H:%M")
            tipo = m.tipo_servicio
            manager = m.manager.nombre if m.manager else ""
            porcentaje_manager = m.manager.porcentaje if m.manager else 0
            if tipo == 'masaje':
                precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=m.tiempo_id).first()
                precio_servicio = precio_obj.precio if precio_obj else 0
            else:
                precio_servicio = m.facial.precio if m.facial else 0

            if m.masajista_id:
                masajista = m.masajista
                masajista_nombre = masajista.nombre
                porcentaje_masajista = masajista.salario.porcentaje if masajista.salario else 0
            elif m.nombre_masajista_especial:
                masajista_nombre = m.nombre_masajista_especial + " (Especial)"
                porcentaje_masajista = 0
            else:
                masajista_nombre = ""
                porcentaje_masajista = 0

            resultado = calcular_salarios(
                precio_servicio=precio_servicio,
                porcentaje_manager=porcentaje_manager,
                porcentaje_masajista=porcentaje_masajista,
                tiempo_minutos=m.tiempo.minutos if m.tiempo else 0,
                precio_domicilio=m.precio_domicilio,
                tipo_servicio=tipo,
                nombre_masajista=masajista_nombre,
                nombre_manager=manager
            )

            total_casa += resultado['salario_casa']
            total_geder += resultado['salario_geder']
            total_manager += resultado['comision_manager']
            total_masajista += resultado['comision_masajista']

            # Solo muestra las columnas seleccionadas
            values = (
                fecha, hora, tipo, masajista_nombre, manager, precio_servicio,
                f"{resultado['salario_casa']:.2f}",
                f"{resultado['salario_geder']:.2f}",
                f"{resultado['comision_manager']:.2f}",
                f"{resultado['comision_masajista']:.2f}"
            )
            tree.insert("", "end", values=values)

        resumen.insert(tk.END, f"Total Casa: ${total_casa:.2f}\n")
        resumen.insert(tk.END, f"Total Geder: ${total_geder:.2f}\n")
        resumen.insert(tk.END, f"Total Manager: ${total_manager:.2f}\n")
        resumen.insert(tk.END, f"Total Masajistas: ${total_masajista:.2f}\n")
        resumen.insert(tk.END, f"Total Servicios: {len(masajes)}\n")

        # --- Resumen por masajista ---
        resumen.insert(tk.END, "\n--- Ganancias por Masajista ---\n")
        masajista_ganancias = {}
        for m in masajes:
            if m.masajista_id:
                nombre = m.masajista.nombre
                if nombre not in masajista_ganancias:
                    masajista_ganancias[nombre] = 0
                tipo = m.tipo_servicio
                if tipo == 'masaje':
                    precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=m.tiempo_id).first()
                    precio_servicio = precio_obj.precio if precio_obj else 0
                else:
                    precio_servicio = m.facial.precio if m.facial else 0
                porcentaje_masajista = m.masajista.salario.porcentaje if m.masajista.salario else 0
                resultado = calcular_salarios(
                    precio_servicio=precio_servicio,
                    porcentaje_manager=m.manager.porcentaje if m.manager else 0,
                    porcentaje_masajista=porcentaje_masajista,
                    tiempo_minutos=m.tiempo.minutos if m.tiempo else 0,
                    precio_domicilio=m.precio_domicilio,
                    tipo_servicio=tipo,
                    nombre_masajista=nombre,
                    nombre_manager=m.manager.nombre if m.manager else ""
                )
                masajista_ganancias[nombre] += resultado['comision_masajista']
        for nombre, ganancia in masajista_ganancias.items():
            resumen.insert(tk.END, f"{nombre}: ${ganancia:.2f}\n")
        # --- Resumen por domicilio ---
        resumen.insert(tk.END, "\n--- Servicios por Domicilio ---\n")
        domicilio_resumen = {}
        for m in masajes:
            if m.domicilio:
                nombre = m.domicilio.descripcion
                if nombre not in domicilio_resumen:
                    domicilio_resumen[nombre] = {"cantidad": 0, "total": 0}
                domicilio_resumen[nombre]["cantidad"] += 1
                domicilio_resumen[nombre]["total"] += m.precio_domicilio if m.precio_domicilio else 0
        for nombre, datos in domicilio_resumen.items():
            resumen.insert(tk.END, f"{nombre}: {datos['cantidad']} servicios, Total domicilio: ${datos['total']:.2f}\n")
         # --- Resumen por manager ---
        resumen.insert(tk.END, "\n--- Ganancias por Manager ---\n")
        manager_ganancias = {}
        for m in masajes:
            if m.manager_id:
                nombre = m.manager.nombre
                if nombre not in manager_ganancias:
                    manager_ganancias[nombre] = 0
                tipo = m.tipo_servicio
                if tipo == 'masaje':
                    precio_obj = session.query(PrecioMasaje).filter_by(tiempo_id=m.tiempo_id).first()
                    precio_servicio = precio_obj.precio if precio_obj else 0
                else:
                    precio_servicio = m.facial.precio if m.facial else 0
                porcentaje_manager = m.manager.porcentaje if m.manager else 0
                resultado = calcular_salarios(
                    precio_servicio=precio_servicio,
                    porcentaje_manager=porcentaje_manager,
                    porcentaje_masajista=m.masajista.salario.porcentaje if m.masajista.salario else 0,
                    tiempo_minutos=m.tiempo.minutos if m.tiempo else 0,
                    precio_domicilio=m.precio_domicilio,
                    tipo_servicio=tipo,
                    nombre_masajista=m.masajista.nombre if m.masajista else "",
                    nombre_manager=nombre
                )
                manager_ganancias[nombre] += resultado['comision_manager']
        for nombre, ganancia in manager_ganancias.items():
            resumen.insert(tk.END, f"{nombre}: ${ganancia:.2f}\n")

        actualizar_columnas()

    aplicar_filtro()
    
def ventana_eliminar_precio_masaje():
    win = tk.Toplevel(root)
    win.title("Eliminar Precio de Masaje")
    win.geometry("400x200")
    precios = session.query(PrecioMasaje).all()
    precio_var = tk.StringVar()
    combo_precio = ttk.Combobox(win, textvariable=precio_var, state="readonly")
    combo_precio['values'] = [f"{p.id} - {p.tiempo.minutos} min - ${p.precio}" for p in precios]
    combo_precio.pack()
    def eliminar():
        if not precio_var.get():
            messagebox.showerror("Error", "Debe seleccionar un precio.")
            return
        precio_id = int(precio_var.get().split(" - ")[0])
        try:
            precio = session.query(PrecioMasaje).filter_by(id=precio_id).first()
            session.delete(precio)
            session.commit()
            messagebox.showinfo("Resultado", "Precio de masaje eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Eliminar", command=eliminar).pack()

def ventana_editar_domicilio():
    win = tk.Toplevel(root)
    win.title("Editar Domicilio")
    win.geometry("400x250")
    domicilios = session.query(Domicilio).all()
    domicilio_var = tk.StringVar()
    combo_domicilio = ttk.Combobox(win, textvariable=domicilio_var, state="readonly")
    combo_domicilio['values'] = [f"{d.id} - {d.descripcion} - ${d.precio}" for d in domicilios]
    combo_domicilio.pack()
    tk.Label(win, text="Nueva Descripción:").pack()
    entry_descripcion = tk.Entry(win)
    entry_descripcion.pack()
    tk.Label(win, text="Nuevo Precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()
    def guardar():
        if not domicilio_var.get():
            messagebox.showerror("Error", "Debe seleccionar un domicilio.")
            return
        domicilio_id = int(domicilio_var.get().split(" - ")[0])
        try:
            domicilio = session.query(Domicilio).filter_by(id=domicilio_id).first()
            if entry_descripcion.get():
                domicilio.descripcion = entry_descripcion.get()
            if entry_precio.get():
                domicilio.precio = float(entry_precio.get())
            session.commit()
            messagebox.showinfo("Resultado", "Domicilio editado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()

def ventana_eliminar_domicilio():
    win = tk.Toplevel(root)
    win.title("Eliminar Domicilio")
    win.geometry("400x200")
    domicilios = session.query(Domicilio).all()
    domicilio_var = tk.StringVar()
    combo_domicilio = ttk.Combobox(win, textvariable=domicilio_var, state="readonly")
    combo_domicilio['values'] = [f"{d.id} - {d.descripcion} - ${d.precio}" for d in domicilios]
    combo_domicilio.pack()
    def eliminar():
        if not domicilio_var.get():
            messagebox.showerror("Error", "Debe seleccionar un domicilio.")
            return
        domicilio_id = int(domicilio_var.get().split(" - ")[0])
        try:
            domicilio = session.query(Domicilio).filter_by(id=domicilio_id).first()
            session.delete(domicilio)
            session.commit()
            messagebox.showinfo("Resultado", "Domicilio eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Eliminar", command=eliminar).pack()

def ventana_editar_tiempo_masaje():
    win = tk.Toplevel(root)
    win.title("Editar Tiempo de Masaje")
    win.geometry("400x200")
    tiempos = session.query(TiempoMasaje).all()
    tiempo_var = tk.StringVar()
    combo_tiempo = ttk.Combobox(win, textvariable=tiempo_var, state="readonly")
    combo_tiempo['values'] = [f"{t.id} - {t.minutos} min" for t in tiempos]
    combo_tiempo.pack()
    tk.Label(win, text="Nuevo Tiempo (min):").pack()
    entry_minutos = tk.Entry(win)
    entry_minutos.pack()
    def guardar():
        if not tiempo_var.get() or not entry_minutos.get():
            messagebox.showerror("Error", "Debe seleccionar un tiempo y escribir el nuevo valor.")
            return
        tiempo_id = int(tiempo_var.get().split(" - ")[0])
        try:
            nuevo_minutos = int(entry_minutos.get())
            if nuevo_minutos <= 0:
                raise ValueError
            tiempo = session.query(TiempoMasaje).filter_by(id=tiempo_id).first()
            tiempo.minutos = nuevo_minutos
            session.commit()
            messagebox.showinfo("Resultado", "Tiempo de masaje editado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()

def ventana_eliminar_tiempo_masaje():
    win = tk.Toplevel(root)
    win.title("Eliminar Tiempo de Masaje")
    win.geometry("400x200")
    tiempos = session.query(TiempoMasaje).all()
    tiempo_var = tk.StringVar()
    combo_tiempo = ttk.Combobox(win, textvariable=tiempo_var, state="readonly")
    combo_tiempo['values'] = [f"{t.id} - {t.minutos} min" for t in tiempos]
    combo_tiempo.pack()
    def eliminar():
        if not tiempo_var.get():
            messagebox.showerror("Error", "Debe seleccionar un tiempo.")
            return
        tiempo_id = int(tiempo_var.get().split(" - ")[0])
        try:
            tiempo = session.query(TiempoMasaje).filter_by(id=tiempo_id).first()
            session.delete(tiempo)
            session.commit()
            messagebox.showinfo("Resultado", "Tiempo de masaje eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Eliminar", command=eliminar).pack()
    
def ventana_editar_precio_masaje():
    win = tk.Toplevel(root)
    win.title("Editar Precio de Masaje")
    win.geometry("400x200")
    precios = session.query(PrecioMasaje).all()
    precio_var = tk.StringVar()
    combo_precio = ttk.Combobox(win, textvariable=precio_var, state="readonly")
    combo_precio['values'] = [f"{p.id} - {p.tiempo.minutos} min - ${p.precio}" for p in precios]
    combo_precio.pack()
    tk.Label(win, text="Nuevo Precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()
    def guardar():
        if not precio_var.get() or not entry_precio.get():
            messagebox.showerror("Error", "Debe seleccionar un precio y escribir el nuevo valor.")
            return
        precio_id = int(precio_var.get().split(" - ")[0])
        try:
            nuevo_precio = float(entry_precio.get())
            if nuevo_precio <= 0:
                raise ValueError
            precio = session.query(PrecioMasaje).filter_by(id=precio_id).first()
            precio.precio = nuevo_precio
            session.commit()
            messagebox.showinfo("Resultado", "Precio de masaje editado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()

def ventana_agregar_salario():
    win = tk.Toplevel(root)
    win.title("Agregar Salario")
    win.geometry("400x200")
    tk.Label(win, text="Porcentaje (%):").pack()
    entry_porcentaje = tk.Entry(win)
    entry_porcentaje.pack()

    def guardar():
        porcentaje_str = entry_porcentaje.get()
        if not porcentaje_str:
            messagebox.showerror("Error", "Debe ingresar un porcentaje.")
            return
        try:
            porcentaje = float(porcentaje_str) / 100  # El usuario debe poner 50 para 50%
            if porcentaje <= 0 or porcentaje > 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Porcentaje inválido.")
            return
        resultado = agregar_salario_gui(porcentaje)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()

def ventana_eliminar_facial():
    win = tk.Toplevel(root)
    win.title("Eliminar Facial")
    win.geometry("400x200")
    faciales = session.query(Facial).all()
    facial_var = tk.StringVar()
    combo_facial = ttk.Combobox(win, textvariable=facial_var, state="readonly")
    combo_facial['values'] = [f"{f.id} - {f.minutos} min - ${f.precio}" for f in faciales]
    combo_facial.pack()
    def eliminar():
        if not facial_var.get():
            messagebox.showerror("Error", "Debe seleccionar un facial.")
            return
        facial_id = int(facial_var.get().split(" - ")[0])
        try:
            facial = session.query(Facial).filter_by(id=facial_id).first()
            session.delete(facial)
            session.commit()
            messagebox.showinfo("Resultado", "Facial eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Eliminar", command=eliminar).pack()

def ventana_editar_facial():
    win = tk.Toplevel(root)
    win.title("Editar Facial")
    win.geometry("400x250")
    faciales = session.query(Facial).all()
    facial_var = tk.StringVar()
    combo_facial = ttk.Combobox(win, textvariable=facial_var, state="readonly")
    combo_facial['values'] = [f"{f.id} - {f.minutos} min - ${f.precio}" for f in faciales]
    combo_facial.pack()
    tk.Label(win, text="Nuevo tiempo (min):").pack()
    entry_minutos = tk.Entry(win)
    entry_minutos.pack()
    tk.Label(win, text="Nuevo precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()
    def guardar():
        if not facial_var.get():
            messagebox.showerror("Error", "Debe seleccionar un facial.")
            return
        facial_id = int(facial_var.get().split(" - ")[0])
        try:
            facial = session.query(Facial).filter_by(id=facial_id).first()
            if entry_minutos.get():
                facial.minutos = int(entry_minutos.get())
            if entry_precio.get():
                facial.precio = float(entry_precio.get())
            session.commit()
            messagebox.showinfo("Resultado", "Facial editado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()
    
def ventana_ver_tiempos_masaje():
    win = tk.Toplevel(root)
    win.title("Tiempos de Masaje")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    tiempos = session.query(TiempoMasaje).all()
    if not tiempos:
        text.insert(tk.END, "No hay tiempos registrados.")
    else:
        for t in tiempos:
            text.insert(tk.END, f"ID: {t.id} | Minutos: {t.minutos}\n")

def ventana_ver_precio_por_tiempo():
    win = tk.Toplevel(root)
    win.title("Precios por Tiempo de Masaje")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    precios = session.query(PrecioMasaje).all()
    if not precios:
        text.insert(tk.END, "No hay precios registrados.")
    else:
        for p in precios:
            text.insert(tk.END, f"Tiempo: {p.tiempo.minutos} min | Precio: ${p.precio}\n")
            
def ventana_registrar_servicio():
    win = tk.Toplevel(root)
    win.title("Registrar Servicio")
    win.geometry("400x600")

    tk.Label(win, text="Tipo de Servicio:").pack()
    tipo_var = tk.StringVar()
    combo_tipo = ttk.Combobox(win, textvariable=tipo_var, state="readonly")
    combo_tipo['values'] = ["masaje", "facial"]
    combo_tipo.pack()

    tk.Label(win, text="Masajista:").pack()
    masajistas = session.query(Masajista).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(win, textvariable=masajista_var, state="readonly")
    combo_masajista['values'] = [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack()

    tk.Label(win, text="Manager:").pack()
    managers = session.query(Manager).all()
    manager_var = tk.StringVar()
    combo_manager = ttk.Combobox(win, textvariable=manager_var, state="readonly")
    combo_manager['values'] = [f"{m.id} - {m.nombre}" for m in managers]
    combo_manager.pack()

    tk.Label(win, text="Tiempo de Masaje (si aplica):").pack()
    tiempos = session.query(TiempoMasaje).all()
    tiempo_var = tk.StringVar()
    combo_tiempo = ttk.Combobox(win, textvariable=tiempo_var, state="readonly")
    combo_tiempo['values'] = [f"{t.id} - {t.minutos} min" for t in tiempos]
    combo_tiempo.pack()

    tk.Label(win, text="Facial (si aplica):").pack()
    faciales = session.query(Facial).all()
    facial_var = tk.StringVar()
    combo_facial = ttk.Combobox(win, textvariable=facial_var, state="readonly")
    combo_facial['values'] = [f"{f.id} - {f.nombre}" for f in faciales]
    combo_facial.pack()

    tk.Label(win, text="Domicilio:").pack()
    domicilios = session.query(Domicilio).all()
    domicilio_var = tk.StringVar()
    combo_domicilio = ttk.Combobox(win, textvariable=domicilio_var, state="readonly")
    combo_domicilio['values'] = [f"{d.id} - {d.descripcion}" for d in domicilios]
    combo_domicilio.pack()

    tk.Label(win, text="Precio Domicilio ($):").pack()
    entry_precio_domicilio = tk.Entry(win)
    entry_precio_domicilio.pack()

    tk.Label(win, text="Fecha (YYYY-MM-DD):").pack()
    entry_fecha = tk.Entry(win)
    entry_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))
    entry_fecha.pack()

    tk.Label(win, text="Hora (HH:MM):").pack()
    entry_hora = tk.Entry(win)
    entry_hora.insert(0, datetime.now().strftime("%H:%M"))
    entry_hora.pack()

    def guardar():
        tipo = tipo_var.get()
        masajista_id = int(masajista_var.get().split(" - ")[0]) if masajista_var.get() else None
        manager_id = int(manager_var.get().split(" - ")[0]) if manager_var.get() else None
        tiempo_id = int(tiempo_var.get().split(" - ")[0]) if tiempo_var.get() else None
        facial_id = int(facial_var.get().split(" - ")[0]) if facial_var.get() else None
        domicilio_id = int(domicilio_var.get().split(" - ")[0]) if domicilio_var.get() else None
        precio_domicilio = float(entry_precio_domicilio.get()) if entry_precio_domicilio.get() else 0
        try:
            fecha = datetime.strptime(entry_fecha.get(), "%Y-%m-%d").date()
            hora = datetime.strptime(entry_hora.get(), "%H:%M").time()
        except ValueError:
            messagebox.showerror("Error", "Fecha u hora inválida.")
            return
        resultado = registrar_servicio_gui(
            tipo, masajista_id, manager_id, tiempo_id, facial_id, domicilio_id, precio_domicilio, fecha, hora
        )
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Registrar", command=guardar).pack()


def ventana_agregar_domicilio():
    win = tk.Toplevel(root)
    win.title("Agregar Domicilio")
    win.geometry("400x200")
    tk.Label(win, text="Descripción:").pack()
    entry_descripcion = tk.Entry(win)
    entry_descripcion.pack()

    tk.Label(win, text="Precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()

    def guardar():
        descripcion = entry_descripcion.get()
        precio_str = entry_precio.get()
        if not descripcion or not precio_str:
            messagebox.showerror("Error", "Debe ingresar descripción y precio.")
            return
        try:
            precio = float(precio_str)
            if precio < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Precio inválido.")
            return
        resultado = agregar_domicilio_gui(descripcion, precio)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()
    
def ventana_agregar_salario():
    win = tk.Toplevel(root)
    win.title("Agregar Salario")
    win.geometry("400x200")
    tk.Label(win, text="Porcentaje (%):").pack()
    entry_porcentaje = tk.Entry(win)
    entry_porcentaje.pack()

    def guardar():
        porcentaje_str = entry_porcentaje.get()
        if not porcentaje_str:
            messagebox.showerror("Error", "Debe ingresar un porcentaje.")
            return
        try:
            porcentaje = float(porcentaje_str) / 100
            if porcentaje <= 0 or porcentaje > 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Porcentaje inválido.")
            return
        try:
            nuevo = Salario(porcentaje=porcentaje)
            session.add(nuevo)
            session.commit()
            messagebox.showinfo("Resultado", f"Salario agregado con id {nuevo.id}")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")

    tk.Button(win, text="Guardar", command=guardar).pack()

def ventana_editar_salario():
    win = tk.Toplevel(root)
    win.title("Editar Salario")
    win.geometry("400x200")
    salarios = session.query(Salario).all()
    salario_var = tk.StringVar()
    combo_salario = ttk.Combobox(win, textvariable=salario_var, state="readonly")
    combo_salario['values'] = [f"{s.id} - {s.porcentaje*100}%" for s in salarios]
    combo_salario.pack()
    tk.Label(win, text="Nuevo Porcentaje (%):").pack()
    entry_porcentaje = tk.Entry(win)
    entry_porcentaje.pack()

    def guardar():
        if not salario_var.get() or not entry_porcentaje.get():
            messagebox.showerror("Error", "Debe seleccionar salario y nuevo porcentaje.")
            return
        salario_id = int(salario_var.get().split(" - ")[0])
        try:
            nuevo_porcentaje = float(entry_porcentaje.get()) / 100
            if nuevo_porcentaje <= 0 or nuevo_porcentaje > 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Porcentaje inválido.")
            return
        try:
            salario = session.query(Salario).filter_by(id=salario_id).first()
            salario.porcentaje = nuevo_porcentaje
            session.commit()
            messagebox.showinfo("Resultado", "Salario actualizado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")

    tk.Button(win, text="Guardar Cambios", command=guardar).pack()
    
def ventana_eliminar_salario():
    win = tk.Toplevel(root)
    win.title("Eliminar Salario")
    win.geometry("400x200")
    salarios = session.query(Salario).all()
    salario_var = tk.StringVar()
    combo_salario = ttk.Combobox(win, textvariable=salario_var, state="readonly")
    combo_salario['values'] = [f"{s.id} - {s.porcentaje*100}%" for s in salarios]
    combo_salario.pack()

    def eliminar():
        if not salario_var.get():
            messagebox.showerror("Error", "Debe seleccionar un salario.")
            return
        salario_id = int(salario_var.get().split(" - ")[0])
        try:
            salario = session.query(Salario).filter_by(id=salario_id).first()
            # Verifica si hay masajistas usando este salario
            masajistas = session.query(Masajista).filter_by(salario_id=salario_id).count()
            if masajistas > 0:
                messagebox.showerror("Error", f"No se puede eliminar: {masajistas} masajista(s) usan este salario.")
                return
            session.delete(salario)
            session.commit()
            messagebox.showinfo("Resultado", "Salario eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")

    tk.Button(win, text="Eliminar", command=eliminar).pack()

def ventana_ver_salarios():
    win = tk.Toplevel(root)
    win.title("Salarios")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    salarios = session.query(Salario).all()
    if not salarios:
        text.insert(tk.END, "No hay salarios registrados.")
    else:
        for s in salarios:
            text.insert(tk.END, f"ID: {s.id} | Porcentaje: {s.porcentaje*100:.2f}%\n")
            
def ventana_agregar_masajista_especial():
    win = tk.Toplevel(root)
    win.title("Agregar Masajista Especial")
    win.geometry("400x200")
    tk.Label(win, text="Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()

    def guardar():
        nombre = entry_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Debe ingresar un nombre.")
            return
        try:
            if session.query(MasajistaEspecial).filter(MasajistaEspecial.nombre.ilike(nombre)).first():
                messagebox.showerror("Error", "Este masajista especial ya existe.")
                return
            nuevo = MasajistaEspecial(nombre=nombre)
            session.add(nuevo)
            session.commit()
            messagebox.showinfo("Resultado", f"Masajista especial '{nombre}' agregado.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")

    tk.Button(win, text="Guardar", command=guardar).pack()
        
def ventana_agregar_facial():
    win = tk.Toplevel(root)
    win.title("Agregar Facial")
    win.geometry("400x250")
    tk.Label(win, text="Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()

    tk.Label(win, text="Duración (minutos):").pack()
    entry_minutos = tk.Entry(win)
    entry_minutos.pack()

    tk.Label(win, text="Precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()

    def guardar():
        nombre = entry_nombre.get()
        minutos_str = entry_minutos.get()
        precio_str = entry_precio.get()
        if not nombre or not minutos_str or not precio_str:
            messagebox.showerror("Error", "Debe ingresar todos los campos.")
            return
        try:
            minutos = int(minutos_str)
            precio = float(precio_str)
            if minutos <= 0 or precio <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Duración o precio inválidos.")
            return
        resultado = agregar_facial_gui(nombre, minutos, precio)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()
    
def ventana_agregar_precio_masaje():
    win = tk.Toplevel(root)
    win.title("Agregar Precio de Masaje")
    win.geometry("400x200")
    tk.Label(win, text="Tiempo de Masaje:").pack()
    tiempos = session.query(TiempoMasaje).all()
    tiempo_var = tk.StringVar()
    combo_tiempo = ttk.Combobox(win, textvariable=tiempo_var, state="readonly")
    combo_tiempo['values'] = [f"{t.id} - {t.minutos} min" for t in tiempos]
    combo_tiempo.pack()

    tk.Label(win, text="Precio ($):").pack()
    entry_precio = tk.Entry(win)
    entry_precio.pack()

    def guardar():
        tiempo_seleccionado = combo_tiempo.get()
        precio_str = entry_precio.get()
        if not tiempo_seleccionado or not precio_str:
            messagebox.showerror("Error", "Debe seleccionar tiempo y precio.")
            return
        try:
            tiempo_id = int(tiempo_seleccionado.split(" - ")[0])
            precio = float(precio_str)
            if precio <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Precio inválido.")
            return
        resultado = agregar_precio_masaje_gui(tiempo_id, precio)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()
def ventana_ver_masajistas():
    win = tk.Toplevel(root)
    win.title("Masajistas")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    masajistas = session.query(Masajista).all()
    if not masajistas:
        text.insert(tk.END, "No hay masajistas registrados.")
    else:
        for m in masajistas:
            salario = f"{m.salario.porcentaje*100:.2f}%" if m.salario else "-"
            text.insert(tk.END, f"ID: {m.id} | Nombre: {m.nombre} | Salario: {salario}\n")
            
def ventana_agregar_tiempo_masaje():
    win = tk.Toplevel(root)
    win.title("Agregar Tiempo de Masaje")
    win.geometry("400x200")
    tk.Label(win, text="Duración (minutos):").pack()
    entry_minutos = tk.Entry(win)
    entry_minutos.pack()

    def guardar():
        minutos_str = entry_minutos.get()
        if not minutos_str:
            messagebox.showerror("Error", "Debe ingresar la duración en minutos.")
            return
        try:
            minutos = int(minutos_str)
            if minutos <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Duración inválida.")
            return
        resultado = agregar_tiempo_masaje_gui(minutos)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()

def ventana_agregar_manager():
    win = tk.Toplevel(root)
    win.title("Agregar Manager")
    win.geometry("400x200")
    tk.Label(win, text="Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()

    tk.Label(win, text="Porcentaje (%):").pack()
    entry_porcentaje = tk.Entry(win)
    entry_porcentaje.pack()

    def guardar():
        nombre = entry_nombre.get()
        porcentaje_str = entry_porcentaje.get()
        if not nombre or not porcentaje_str:
            messagebox.showerror("Error", "Debe ingresar nombre y porcentaje.")
            return
        try:
            porcentaje = float(porcentaje_str) / 100  # Convierte a decimal
        except ValueError:
            messagebox.showerror("Error", "Porcentaje inválido.")
            return
        resultado = agregar_manager_gui(nombre, porcentaje)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()

    tk.Button(win, text="Guardar", command=guardar).pack()

def ventana_ver_masajistas_especiales():
    win = tk.Toplevel(root)
    win.title("Masajistas Especiales")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    masajistas = session.query(MasajistaEspecial).all()
    if not masajistas:
        text.insert(tk.END, "No hay masajistas especiales registrados.")
    else:
        for m in masajistas:
            text.insert(tk.END, f"ID: {m.id} | Nombre: {m.nombre}\n")

def ventana_eliminar_masajista_especial():
    win = tk.Toplevel(root)
    win.title("Eliminar Masajista Especial")
    win.geometry("400x200")
    masajistas = session.query(MasajistaEspecial).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(win, textvariable=masajista_var, state="readonly")
    combo_masajista['values'] = [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack()
    def eliminar():
        if not masajista_var.get():
            messagebox.showerror("Error", "Debe seleccionar un masajista especial.")
            return
        masajista_id = int(masajista_var.get().split(" - ")[0])
        try:
            masajista = session.query(MasajistaEspecial).filter_by(id=masajista_id).first()
            session.delete(masajista)
            session.commit()
            messagebox.showinfo("Resultado", "Masajista especial eliminado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Eliminar", command=eliminar).pack()
    
def ventana_agregar_masajista():
    win = tk.Toplevel(root)
    win.title("Agregar Masajista")
    win.geometry("400x200")
    tk.Label(win, text="Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()

    tk.Label(win, text="Salario:").pack()
    salarios = session.query(Salario).all()
    salario_var = tk.StringVar()
    combo_salario = ttk.Combobox(win, textvariable=salario_var, state="readonly")
    combo_salario['values'] = [f"{s.id} - {s.porcentaje*100}%" for s in salarios]
    combo_salario.pack()

    def guardar():
        nombre = entry_nombre.get()
        salario_seleccionado = combo_salario.get()
        if not nombre or not salario_seleccionado:
            messagebox.showerror("Error", "Debe ingresar nombre y seleccionar salario.")
            return
        salario_id = int(salario_seleccionado.split(" - ")[0])
        resultado = agregar_masajista_gui(nombre, salario_id)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()
    tk.Button(win, text="Guardar", command=guardar).pack()
    

def ventana_editar_masajista():
    win = tk.Toplevel(root)
    win.title("Editar Masajista")
    win.geometry("400x250")
    masajistas = session.query(Masajista).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(win, textvariable=masajista_var, state="readonly")
    combo_masajista['values'] = [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack()
    tk.Label(win, text="Nuevo Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()
    tk.Label(win, text="Nuevo Salario:").pack()
    salarios = session.query(Salario).all()
    salario_var = tk.StringVar()
    combo_salario = ttk.Combobox(win, textvariable=salario_var, state="readonly")
    combo_salario['values'] = [f"{s.id} - {s.porcentaje*100}%" for s in salarios]
    combo_salario.pack()
    def guardar():
        if not masajista_var.get() or not entry_nombre.get() or not salario_var.get():
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return
        masajista_id = int(masajista_var.get().split(" - ")[0])
        nuevo_nombre = entry_nombre.get()
        nuevo_salario_id = int(salario_var.get().split(" - ")[0])
        resultado = editar_masajista_gui(masajista_id, nuevo_nombre, nuevo_salario_id)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()

def ventana_editar_masajista_especial():
    win = tk.Toplevel(root)
    win.title("Editar Masajista Especial")
    win.geometry("400x200")
    masajistas = session.query(MasajistaEspecial).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(win, textvariable=masajista_var, state="readonly")
    combo_masajista['values'] = [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack()
    tk.Label(win, text="Nuevo Nombre:").pack()
    entry_nombre = tk.Entry(win)
    entry_nombre.pack()
    def guardar():
        if not masajista_var.get() or not entry_nombre.get():
            messagebox.showerror("Error", "Debe seleccionar y escribir el nuevo nombre.")
            return
        masajista_id = int(masajista_var.get().split(" - ")[0])
        nuevo_nombre = entry_nombre.get().strip()
        try:
            masajista = session.query(MasajistaEspecial).filter_by(id=masajista_id).first()
            masajista.nombre = nuevo_nombre
            session.commit()
            messagebox.showinfo("Resultado", "Masajista especial editado correctamente.")
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"Error: {e}")
    tk.Button(win, text="Guardar Cambios", command=guardar).pack()
    
def ventana_eliminar_masajista():
    win = tk.Toplevel(root)
    win.title("Eliminar Masajista")
    win.geometry("400x200")
    masajistas = session.query(Masajista).all()
    masajista_var = tk.StringVar()
    combo_masajista = ttk.Combobox(win, textvariable=masajista_var, state="readonly")
    combo_masajista['values'] = [f"{m.id} - {m.nombre}" for m in masajistas]
    combo_masajista.pack()
    def eliminar():
        if not masajista_var.get():
            messagebox.showerror("Error", "Debe seleccionar un masajista.")
            return
        masajista_id = int(masajista_var.get().split(" - ")[0])
        resultado = eliminar_masajista_gui(masajista_id)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()
    tk.Button(win, text="Eliminar", command=eliminar).pack() 

def ventana_reporte_ganancias_masajista():
    win = tk.Toplevel(root)
    win.title("Ganancias por Masajista")
    win.geometry("400x400")
    text = tk.Text(win, width=50, height=20)
    text.pack()
    reporte = reporte_ganancias_masajista_gui()
    text.insert(tk.END, reporte)

def ventana_papelera():
    win = tk.Toplevel(root)
    win.title("Papelera")
    win.geometry("800x400")
    text = tk.Text(win, width=80, height=20)
    text.pack()
    contenido = obtener_papelera_gui()
    text.insert(tk.END, contenido)

def ventana_restaurar_masajista():
    win = tk.Toplevel(root)
    win.title("Restaurar Masajista de Papelera")
    win.geometry("500x200")
    elementos = session.query(Papelera).filter_by(tabla_origen="masajista").all()
    papelera_var = tk.StringVar()
    combo_papelera = ttk.Combobox(win, textvariable=papelera_var, state="readonly")
    combo_papelera['values'] = [f"{e.id} | {e.datos}" for e in elementos]
    combo_papelera.pack()
    def restaurar():
        if not papelera_var.get():
            messagebox.showerror("Error", "Debe seleccionar un elemento.")
            return
        papelera_id = int(papelera_var.get().split(" | ")[0])
        resultado = restaurar_masajista_desde_papelera_gui(papelera_id)
        messagebox.showinfo("Resultado", resultado)
        win.destroy()
    tk.Button(win, text="Restaurar", command=restaurar).pack()
    
def obtener_papelera_gui():
    elementos = session.query(Papelera).order_by(Papelera.fecha_eliminacion.desc()).all()
    if not elementos:
        return "La papelera está vacía."
    lines = []
    for e in elementos:
        lines.append(f"{e.id} | {e.tabla_origen} | {e.fecha_eliminacion.strftime('%Y-%m-%d %H:%M')} | {e.datos}")
    return "\n".join(lines)
    
def ventana_historial():
    win = tk.Toplevel(root)
    win.title("Historial de Servicios")
    win.geometry("800x400")
    text = tk.Text(win, width=80, height=20)
    text.pack()
    historial = mostrar_historial_str()
    text.insert(tk.END, historial)


# --- LOGIN Y GESTIÓN DE USUARIOS ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def crear_usuario_admin_si_no_existe():
    if session.query(Usuario).count() == 0:
        admin = Usuario(username="admin", password=hash_password("admin"), es_admin=1)
        session.add(admin)
        session.commit()

def ventana_login():
    login_win = tk.Tk()
    login_win.title("Login - Gestión de Masajes")
    login_win.geometry("350x200")
    login_win.resizable(False, False)
    tk.Label(login_win, text="Usuario:").pack(pady=5)
    entry_user = tk.Entry(login_win)
    entry_user.pack(pady=2)
    tk.Label(login_win, text="Contraseña:").pack(pady=5)
    entry_pass = tk.Entry(login_win, show="*")
    entry_pass.pack(pady=2)
    msg = tk.Label(login_win, text="", fg="red")
    msg.pack()

    def intentar_login():
        user = entry_user.get().strip()
        pwd = entry_pass.get().strip()
        if not user or not pwd:
            msg.config(text="Completa ambos campos")
            return
        usuario = session.query(Usuario).filter_by(username=user).first()
        if usuario and usuario.password == hash_password(pwd):
            login_win.destroy()
            main_app(usuario)
        else:
            msg.config(text="Usuario o contraseña incorrectos")

    tk.Button(login_win, text="Entrar", command=intentar_login).pack(pady=10)
    login_win.mainloop()


def main_app(usuario):
    global root, usuario_actual
    usuario_actual = usuario
    root = tk.Tk()
    root.title("Gestión de Masajes")
    root.geometry("1100x700")
    root.configure(bg="#f0f4f8")

    # --- Cargar imágenes de iconos y mantener referencias ---
    icon_add = resize_icon("icons/add.png")
    icon_edit = resize_icon("icons/edit.png")
    icon_delete = resize_icon("icons/delete.png")
    icon_person = resize_icon("icons/person.png")
    icon_ver_masajist = resize_icon("icons/ver_masajist.png")
    icon_visual = resize_icon("icons/visual.png")
    icon_bd = resize_icon("icons/bd.png")
    icon_restore = resize_icon("icons/restore.png")
    icon_restaurar = resize_icon("icons/restaurar.png")
    # Guardar referencias para evitar garbage collection
    root.icon_images = [icon_add, icon_edit, icon_delete, icon_person, icon_ver_masajist, icon_visual, icon_restaurar]

    menubar = tk.Menu(root, bg="#e3eaf2", fg="#222222", activebackground="#1976d2", activeforeground="white", bd=2)

    # Menú Agregar (siempre visible)
    menu_agregar = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
    menu_agregar.add_command(label="Registrar Servicio", image=icon_add, compound="left", command=ventana_registrar_servicio)
    menu_agregar.add_command(label="Masajista", image=icon_add, compound="left", command=ventana_agregar_masajista)
    menu_agregar.add_command(label="Domicilio", image=icon_add, compound="left", command=ventana_agregar_domicilio)
    menu_agregar.add_command(label="Facial", image=icon_add, compound="left", command=ventana_agregar_facial)
    menu_agregar.add_command(label="Precio de Masaje", image=icon_add, compound="left", command=ventana_agregar_precio_masaje)
    menu_agregar.add_command(label="Tiempo de Masaje", image=icon_add, compound="left", command=ventana_agregar_tiempo_masaje)
    menu_agregar.add_command(label="Manager", image=icon_add, compound="left", command=ventana_agregar_manager)
    menu_agregar.add_command(label="Salario", image=icon_add, compound="left", command=ventana_agregar_salario)
    menu_agregar.add_command(label="Masajista Especial", image=icon_add, compound="left", command=ventana_agregar_masajista_especial)
    menubar.add_cascade(label="Agregar", menu=menu_agregar)

    # Menú Editar y Eliminar solo para admin
    if usuario.es_admin:
        menu_editar = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
        menu_editar.add_command(label="Masajista", image=icon_edit, compound="left", command=ventana_editar_masajista)
        menu_editar.add_command(label="Facial", image=icon_edit, compound="left", command=ventana_editar_facial)
        menu_editar.add_command(label="Domicilio", image=icon_edit, compound="left", command=ventana_editar_domicilio)
        menu_editar.add_command(label="Precio de Masaje", image=icon_edit, compound="left", command=ventana_editar_precio_masaje)
        menu_editar.add_command(label="Tiempo de Masaje", image=icon_edit, compound="left", command=ventana_editar_tiempo_masaje)
        menu_editar.add_command(label="Salario", image=icon_edit, compound="left", command=ventana_editar_salario)
        menu_editar.add_command(label="Masajista Especial", image=icon_edit, compound="left", command=ventana_editar_masajista_especial)
        menubar.add_cascade(label="Editar", menu=menu_editar)

        menu_eliminar = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
        menu_eliminar.add_command(label="Masajista", image=icon_delete, compound="left", command=ventana_eliminar_masajista)
        menu_eliminar.add_command(label="Facial", image=icon_delete, compound="left", command=ventana_eliminar_facial)
        menu_eliminar.add_command(label="Domicilio", image=icon_delete, compound="left", command=ventana_eliminar_domicilio)
        menu_eliminar.add_command(label="Precio de Masaje", image=icon_delete, compound="left", command=ventana_eliminar_precio_masaje)
        menu_eliminar.add_command(label="Tiempo de Masaje", image=icon_delete, compound="left", command=ventana_eliminar_tiempo_masaje)
        menu_eliminar.add_command(label="Salario", image=icon_delete, compound="left", command=ventana_eliminar_salario)
        menu_eliminar.add_command(label="Masajista Especial", image=icon_delete, compound="left", command=ventana_eliminar_masajista_especial)
        menubar.add_cascade(label="Eliminar", menu=menu_eliminar)

    # Menú Ver
    menu_ver = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
    menu_ver.add_command(label="Ver Masajistas", image=icon_visual, compound="left", command=ventana_ver_masajistas)
    menu_ver.add_command(label="Ver Masajistas Especiales", image=icon_visual, compound="left", command=ventana_ver_masajistas_especiales)
    menu_ver.add_command(label="Ver Historial", image=icon_visual, compound="left", command=ventana_historial)
    menu_ver.add_command(label="Historial Filtrado", image=icon_visual, compound="left", command=ventana_historial_filtrado)
    menu_ver.add_command(label="Ganancias por Masajista (Filtrado)", image=icon_visual, compound="left", command=ventana_ganancias_por_masajista)
    menu_ver.add_command(label="Ver Tiempos de Masaje", image=icon_visual, compound="left", command=ventana_ver_tiempos_masaje)
    menu_ver.add_command(label="Ver Precios por Tiempo", image=icon_visual, compound="left", command=ventana_ver_precio_por_tiempo)
    menu_ver.add_command(label="Ver Papelera", image=icon_visual, compound="left", command=ventana_papelera)
    menu_ver.add_command(label="Ver Salarios", image=icon_visual, compound="left", command=ventana_ver_salarios)
    menubar.add_cascade(label="Ver", menu=menu_ver)

    # Menú Usuarios (solo admin)
    if usuario.es_admin:
        menu_usuarios = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
        menu_usuarios.add_command(label="Ver Usuarios", image=icon_person, compound="left", command=ventana_ver_usuarios)
        menu_usuarios.add_command(label="Crear Usuario", image=icon_person, compound="left", command=ventana_crear_usuario)
        menu_usuarios.add_command(label="Editar Usuario", image=icon_person, compound="left", command=ventana_editar_usuario)
        menu_usuarios.add_command(label="Eliminar Usuario", image=icon_person, compound="left", command=ventana_eliminar_usuario)
        menu_usuarios.add_separator()
        menu_usuarios.add_command(label="Cambiar de Usuario", command=ventana_cambiar_usuario)
        menubar.add_cascade(label="Usuarios", menu=menu_usuarios)

    # Menú Restaurar solo para admin
    if usuario.es_admin:
        menu_restaurar = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
        menu_restaurar.add_command(label="Restaurar Masajista", image=icon_restaurar, compound="left", command=ventana_restaurar_masajista)
        menu_restaurar.add_command(label="Restaurar Manager", image=icon_restaurar, compound="left", command=ventana_restaurar_manager)
        menu_restaurar.add_command(label="Restaurar Tiempo de Masaje", image=icon_restaurar, compound="left", command=ventana_restaurar_tiempo_masaje)
        menu_restaurar.add_command(label="Restaurar Precio de Masaje", image=icon_restaurar, compound="left", command=ventana_restaurar_precio_masaje)
        menubar.add_cascade(label="Restaurar", menu=menu_restaurar)

    # Menú Configuración solo para admin
    if usuario.es_admin:
        menu_config = tk.Menu(menubar, tearoff=0, bg="#e3eaf2", fg="#222222")
        menu_config.add_command(label="Salvar Base de Datos", image=icon_bd, compound="left", command=ventana_exportar_bd)
        menu_config.add_command(label="Restaurar Base de Datos", image=icon_restore, compound="left", command=ventana_importar_bd)
        menu_config.add_separator()
        menu_config.add_command(label="Salir", command=root.destroy)
        menubar.add_cascade(label="Configuración", menu=menu_config)
    else:
        menubar.add_command(label="Salir", command=root.destroy)

    root.config(menu=menubar)

    # --- Mejora visual con estilos ---
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('TFrame', background='#f0f4f8')
    style.configure('TLabel', background='#f0f4f8', foreground='#222222', font=('Arial', 11))
    style.configure('TButton', font=('Arial', 11), padding=6, background='#1976d2', foreground='white')
    style.map('TButton', background=[('active', '#1565c0')])

    root.mainloop()

# ==============================================
# FUNCIONES DE GESTIÓN DE USUARIOS
# ==============================================

def ventana_ver_usuarios():
    win = tk.Toplevel(root)
    win.title("Usuarios")
    win.geometry("400x300")
    text = tk.Text(win, width=40, height=15)
    text.pack()
    usuarios = session.query(Usuario).all()
    if not usuarios:
        text.insert(tk.END, "No hay usuarios registrados.")
    else:
        for u in usuarios:
            tipo = "Admin" if u.es_admin else "Usuario"
            text.insert(tk.END, f"ID: {u.id} | Usuario: {u.username} | Tipo: {tipo}\n")

def ventana_crear_usuario():
    win = tk.Toplevel(root)
    win.title("Crear Usuario")
    win.geometry("350x220")
    tk.Label(win, text="Usuario:").pack(pady=5)
    entry_user = tk.Entry(win)
    entry_user.pack()
    tk.Label(win, text="Contraseña:").pack(pady=5)
    entry_pass = tk.Entry(win, show="*")
    entry_pass.pack()
    es_admin_var = tk.IntVar()
    tk.Checkbutton(win, text="Administrador", variable=es_admin_var).pack(pady=5)
    msg = tk.Label(win, text="", fg="red")
    msg.pack()
    
    def crear():
        user = entry_user.get().strip()
        pwd = entry_pass.get().strip()
        if not user or not pwd:
            msg.config(text="Completa ambos campos")
            return
        if session.query(Usuario).filter_by(username=user).first():
            msg.config(text="Usuario ya existe")
            return
        nuevo = Usuario(
            username=user, 
            password=hash_password(pwd), 
            es_admin=bool(es_admin_var.get())
        )
        session.add(nuevo)
        session.commit()
        messagebox.showinfo("Usuario", "Usuario creado correctamente", parent=win)
        win.destroy()
    
    tk.Button(win, text="Crear", command=crear).pack(pady=10)

def ventana_editar_usuario():
    win = tk.Toplevel(root)
    win.title("Editar Usuario")
    win.geometry("350x250")
    usuarios = session.query(Usuario).all()
    tk.Label(win, text="Selecciona usuario:").pack(pady=5)
    user_var = tk.StringVar()
    combo = ttk.Combobox(win, textvariable=user_var, state="readonly")
    combo['values'] = [f"{u.id} - {u.username}" for u in usuarios]
    combo.pack()
    tk.Label(win, text="Nueva contraseña:").pack(pady=5)
    entry_pass = tk.Entry(win, show="*")
    entry_pass.pack()
    es_admin_var = tk.IntVar()
    tk.Checkbutton(win, text="Administrador", variable=es_admin_var).pack(pady=5)
    msg = tk.Label(win, text="", fg="red")
    msg.pack()
    
    def cargar_usuario(event=None):
        if user_var.get():
            user_id = int(user_var.get().split(" - ")[0])
            usuario = session.query(Usuario).filter_by(id=user_id).first()
            es_admin_var.set(1 if usuario.es_admin else 0)
    
    combo.bind("<<ComboboxSelected>>", cargar_usuario)
    
    def editar():
        if not user_var.get():
            msg.config(text="Selecciona usuario")
            return
        user_id = int(user_var.get().split(" - ")[0])
        usuario = session.query(Usuario).filter_by(id=user_id).first()
        if entry_pass.get():
            usuario.password = hash_password(entry_pass.get())
        usuario.es_admin = bool(es_admin_var.get())
        session.commit()
        messagebox.showinfo("Usuario", "Usuario editado", parent=win)
        win.destroy()
    
    tk.Button(win, text="Guardar Cambios", command=editar).pack(pady=10)

def ventana_eliminar_usuario():
    win = tk.Toplevel(root)
    win.title("Eliminar Usuario")
    win.geometry("350x200")
    usuarios = session.query(Usuario).all()
    tk.Label(win, text="Selecciona usuario:").pack(pady=5)
    user_var = tk.StringVar()
    combo = ttk.Combobox(win, textvariable=user_var, state="readonly")
    combo['values'] = [f"{u.id} - {u.username}" for u in usuarios]
    combo.pack()
    msg = tk.Label(win, text="", fg="red")
    msg.pack()
    
    def eliminar():
        if not user_var.get():
            msg.config(text="Selecciona usuario")
            return
        user_id = int(user_var.get().split(" - ")[0])
        usuario = session.query(Usuario).filter_by(id=user_id).first()
        if usuario.username == "admin":
            msg.config(text="No puedes eliminar el admin principal")
            return
        session.delete(usuario)
        session.commit()
        messagebox.showinfo("Usuario", "Usuario eliminado", parent=win)
        win.destroy()
    
    tk.Button(win, text="Eliminar", command=eliminar).pack(pady=10)

def ventana_cambiar_usuario():
    if messagebox.askyesno("Cambiar de Usuario", "¿Está seguro que desea cerrar la sesión y cambiar de usuario?"):
        root.destroy()
        ventana_login()

# ==============================================
# FUNCIONES DE CONFIGURACIÓN DE BD
# ==============================================

def ventana_exportar_bd():
    win = tk.Toplevel(root)
    win.title("Exportar Base de Datos")
    win.geometry("500x150")
    tk.Label(win, text="Seleccione la ubicación para guardar la base de datos actual (masajes.db):").pack(pady=10)
    
    def seleccionar_destino():
        file_path = filedialog.asksaveasfilename(
            parent=win,
            title="Guardar base de datos como...",
            defaultextension=".db",
            filetypes=[("Base de datos SQLite", "*.db"), ("Todos los archivos", "*.*")]
        )
        if file_path:
            try:
                shutil.copyfile("masajes.db", file_path)
                messagebox.showinfo("Exportar", f"Base de datos exportada correctamente a:\n{file_path}", parent=win)
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar la base de datos:\n{e}", parent=win)
    
    tk.Button(win, text="Seleccionar ubicación y exportar", command=seleccionar_destino).pack(pady=20)

def ventana_importar_bd():
    win = tk.Toplevel(root)
    win.title("Restaurar Base de Datos")
    win.geometry("500x150")
    tk.Label(win, text="Seleccione el archivo de base de datos para restaurar (masajes.db):").pack(pady=10)
    
    def seleccionar_origen():
        file_path = filedialog.askopenfilename(
            parent=win,
            title="Seleccionar base de datos para restaurar",
            filetypes=[("Base de datos SQLite", "*.db"), ("Todos los archivos", "*.*")]
        )
        if file_path:
            try:
                # Cerrar la sesión actual primero
                session.close()
                # Hacer copia de seguridad de la base de datos actual
                if os.path.exists("masajes.db"):
                    shutil.copyfile("masajes.db", "masajes_backup.db")
                # Copiar la nueva base de datos
                shutil.copyfile(file_path, "masajes.db")
                messagebox.showinfo(
                    "Restaurar", 
                    f"Base de datos restaurada correctamente desde:\n{file_path}\n"
                    "La aplicación se reiniciará para aplicar los cambios.", 
                    parent=win
                )
                win.destroy()
                # Reiniciar la aplicación
                root.destroy()
                ventana_login()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo restaurar la base de datos:\n{e}", parent=win)
                # Reabrir la sesión si hubo error

    
    tk.Button(win, text="Seleccionar archivo y restaurar", command=seleccionar_origen).pack(pady=20)

# ==============================================
# FUNCIONES DE RESTAURACIÓN
# ==============================================

def ventana_restaurar_masajista():
    win = tk.Toplevel(root)
    win.title("Restaurar Masajista de Papelera")
    win.geometry("500x200")
    elementos = session.query(Papelera).filter_by(tabla_origen="masajista").all()
    papelera_var = tk.StringVar()
    combo_papelera = ttk.Combobox(win, textvariable=papelera_var, state="readonly")
    combo_papelera['values'] = [f"{e.id} | {e.datos}" for e in elementos]
    combo_papelera.pack(pady=10)
    
    def restaurar():
        if not papelera_var.get():
            messagebox.showerror("Error", "Debe seleccionar un elemento.", parent=win)
            return
        papelera_id = int(papelera_var.get().split(" | ")[0])
        resultado = restaurar_masajista_desde_papelera_gui(papelera_id)
        messagebox.showinfo("Resultado", resultado, parent=win)
        win.destroy()
    
    tk.Button(win, text="Restaurar", command=restaurar).pack(pady=10)

def ventana_restaurar_manager():
    win = tk.Toplevel(root)
    win.title("Restaurar Manager de Papelera")
    win.geometry("500x200")
    elementos = session.query(Papelera).filter_by(tabla_origen="manager").all()
    papelera_var = tk.StringVar()
    combo_papelera = ttk.Combobox(win, textvariable=papelera_var, state="readonly")
    combo_papelera['values'] = [f"{e.id} | {e.datos}" for e in elementos]
    combo_papelera.pack(pady=10)
    
    def restaurar():
        if not papelera_var.get():
            messagebox.showerror("Error", "Debe seleccionar un elemento.", parent=win)
            return
        papelera_id = int(papelera_var.get().split(" | ")[0])
        elemento = session.query(Papelera).filter_by(id=papelera_id, tabla_origen="manager").first()
        if not elemento:
            messagebox.showerror("Error", "Elemento no encontrado en la papelera.", parent=win)
            return
        
        try:
            datos = json.loads(elemento.datos_completos)
            manager = Manager(
                nombre=datos["nombre"], 
                porcentaje=float(datos["porcentaje"])
            )
            session.add(manager)
            session.delete(elemento)
            session.commit()
            messagebox.showinfo("Resultado", "Manager restaurado correctamente.", parent=win)
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"No se pudo restaurar: {str(e)}", parent=win)
    
    tk.Button(win, text="Restaurar", command=restaurar).pack(pady=10)

def ventana_restaurar_tiempo_masaje():
    win = tk.Toplevel(root)
    win.title("Restaurar Tiempo de Masaje de Papelera")
    win.geometry("500x200")
    elementos = session.query(Papelera).filter_by(tabla_origen="tiempo_masaje").all()
    papelera_var = tk.StringVar()
    combo_papelera = ttk.Combobox(win, textvariable=papelera_var, state="readonly")
    combo_papelera['values'] = [f"{e.id} | {e.datos}" for e in elementos]
    combo_papelera.pack(pady=10)
    
    def restaurar():
        if not papelera_var.get():
            messagebox.showerror("Error", "Debe seleccionar un elemento.", parent=win)
            return
        papelera_id = int(papelera_var.get().split(" | ")[0])
        elemento = session.query(Papelera).filter_by(id=papelera_id, tabla_origen="tiempo_masaje").first()
        if not elemento:
            messagebox.showerror("Error", "Elemento no encontrado en la papelera.", parent=win)
            return
        
        try:
            datos = json.loads(elemento.datos_completos)
            tiempo = TiempoMasaje(minutos=int(datos["minutos"]))
            session.add(tiempo)
            session.delete(elemento)
            session.commit()
            messagebox.showinfo("Resultado", "Tiempo de masaje restaurado correctamente.", parent=win)
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"No se pudo restaurar: {str(e)}", parent=win)
    
    tk.Button(win, text="Restaurar", command=restaurar).pack(pady=10)

def ventana_restaurar_precio_masaje():
    win = tk.Toplevel(root)
    win.title("Restaurar Precio de Masaje de Papelera")
    win.geometry("500x200")
    elementos = session.query(Papelera).filter_by(tabla_origen="precio_masaje").all()
    papelera_var = tk.StringVar()
    combo_papelera = ttk.Combobox(win, textvariable=papelera_var, state="readonly")
    combo_papelera['values'] = [f"{e.id} | {e.datos}" for e in elementos]
    combo_papelera.pack(pady=10)
    
    def restaurar():
        if not papelera_var.get():
            messagebox.showerror("Error", "Debe seleccionar un elemento.", parent=win)
            return
        papelera_id = int(papelera_var.get().split(" | ")[0])
        elemento = session.query(Papelera).filter_by(id=papelera_id, tabla_origen="precio_masaje").first()
        if not elemento:
            messagebox.showerror("Error", "Elemento no encontrado en la papelera.", parent=win)
            return
        
        try:
            datos = json.loads(elemento.datos_completos)
            precio = PrecioMasaje(
                tiempo_id=int(datos["tiempo_id"]),
                precio=float(datos["precio"])
            )
            session.add(precio)
            session.delete(elemento)
            session.commit()
            messagebox.showinfo("Resultado", "Precio de masaje restaurado correctamente.", parent=win)
            win.destroy()
        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", f"No se pudo restaurar: {str(e)}", parent=win)
    
    tk.Button(win, text="Restaurar", command=restaurar).pack(pady=10)

# ==============================================
# INICIO DE LA APLICACIÓN
# ==============================================

if __name__ == "__main__":
    crear_usuario_admin_si_no_existe()
    ventana_login()