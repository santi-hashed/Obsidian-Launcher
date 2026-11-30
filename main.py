from datetime import datetime
import hashlib
import json
import os
import subprocess
import threading
import time
from tkinter import filedialog, messagebox
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

ARCHIVO_USUARIOS = "obsidian_cuentas.json"

COLOR_FONDO = "#09090b"
COLOR_PANEL = "#121217"
COLOR_TARJETA = "#1c1c24"
COLOR_JUGAR = "#10b981"
COLOR_JUGAR_HOVER = "#059669"

TEMAS_ACENTO = {
    "🔮 Morado Obsidiana": ("#a855f7", "#9333ea"),
    "💎 Azul Diamante": ("#38bdf8", "#0284c7"),
    "🌿 Verde Esmeralda": ("#10b981", "#059669"),
    "🔥 Rojo Carmesí": ("#ef4444", "#dc2626"),
}


class ObsidianLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()

    self.title("Obsidian Launcher")
    self.geometry("1220x700")
    self.minsize(1000, 600)
    self.configure(fg_color=COLOR_FONDO)

    self.usuarios = self.cargar_usuarios()
    self.usuario_actual = None
    self.filtro_categoria = "Todos"
    self.tema_actual = "🔮 Morado Obsidiana"

    self.mostrar_pantalla_login()

  def cargar_usuarios(self):
    if os.path.exists(ARCHIVO_USUARIOS):
      try:
        with open(ARCHIVO_USUARIOS, "r", encoding="utf-8") as f:
          return json.load(f)
      except Exception:
        return {}
    return {}

  def guardar_usuarios(self):
    with open(ARCHIVO_USUARIOS, "w", encoding="utf-8") as f:
      json.dump(self.usuarios, f, indent=4, ensure_ascii=False)

  def encriptar_clave(self, clave):
    return hashlib.sha256(clave.encode("utf-8")).hexdigest()

  def limpiar_ventana(self):
    for widget in self.winfo_children():
      widget.destroy()

  def colores_tema(self):
    return TEMAS_ACENTO.get(self.tema_actual, ("#a855f7", "#9333ea"))

  def asegurar_datos_usuario(self, user):
    datos = self.usuarios.get(user, {})
    datos.setdefault("juegos", [])
    datos.setdefault("amigos", [])
    datos.setdefault("estado", "● En línea")
    datos.setdefault("chats", {})
    datos.setdefault("tema", "🔮 Morado Obsidiana")
    for j in datos.get("juegos", []):
      j.setdefault("minutos", 0)
      j.setdefault("favorito", False)
      j.setdefault("categoria", "Acción")

  def calcular_progreso(self, user):
    datos = self.usuarios.get(user, {})
    juegos = datos.get("juegos", [])
    amigos = datos.get("amigos", [])
    total_min = sum(j.get("minutos", 0) for j in juegos)

    xp = (len(juegos) * 50) + (len(amigos) * 40) + (total_min * 2)
    nivel = (xp // 150) + 1
    progreso_nivel = (xp % 150) / 150.0

    medallas = []
    if len(juegos) >= 1:
      medallas.append("🎮 Gamer")
    if len(juegos) >= 5:
      medallas.append("📚 Coleccionista")
    if len(amigos) >= 1:
      medallas.append("🤝 Sociable")
    if total_min >= 60:
      medallas.append("⏱ Veterano")

    return nivel, xp, progreso_nivel, total_min, medallas

  # ==========================================
  # PANTALLA 1: LOGIN Y REGISTRO
  # ==========================================
  def mostrar_pantalla_login(self):
    self.limpiar_ventana()
    color_acento, color_hover = self.colores_tema()

    card = ctk.CTkFrame(
        self,
        width=380,
        height=440,
        corner_radius=16,
        fg_color=COLOR_PANEL,
        border_width=1,
        border_color="#27272a",
    )
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    lbl_logo = ctk.CTkLabel(
        card,
        text="🔮 OBSIDIAN",
        font=("Segoe UI", 26, "bold"),
        text_color=color_acento,
    )
    lbl_logo.pack(pady=(35, 2))

    lbl_sub = ctk.CTkLabel(
        card,
        text="Inicia sesión o crea tu cuenta gamer",
        font=("Segoe UI", 12),
        text_color="#a1a1aa",
    )
    lbl_sub.pack(pady=(0, 25))

    self.entry_user = ctk.CTkEntry(
        card,
        placeholder_text="Nombre de usuario",
        width=280,
        height=40,
        corner_radius=8,
        fg_color=COLOR_TARJETA,
        border_color="#3f3f46",
    )
    self.entry_user.pack(pady=8)

    self.entry_pass = ctk.CTkEntry(
        card,
        placeholder_text="Contraseña",
        show="•",
        width=280,
        height=40,
        corner_radius=8,
        fg_color=COLOR_TARJETA,
        border_color="#3f3f46",
    )
    self.entry_pass.pack(pady=8)

    btn_login = ctk.CTkButton(
        card,
        text="Iniciar Sesión",
        width=280,
        height=42,
        corner_radius=8,
        font=("Segoe UI", 14, "bold"),
        fg_color=color_acento,
        hover_color=color_hover,
        text_color="#ffffff",
        command=self.iniciar_sesion,
    )
    btn_login.pack(pady=(20, 10))

    btn_reg = ctk.CTkButton(
        card,
        text="Crear Cuenta Nueva",
        width=280,
        height=38,
        corner_radius=8,
        font=("Segoe UI", 13),
        fg_color="transparent",
        border_width=1,
        border_color="#3f3f46",
        hover_color=COLOR_TARJETA,
        text_color="#e4e4e7",
        command=self.registrar_usuario,
    )
    btn_reg.pack(pady=4)

  def iniciar_sesion(self):
    user = self.entry_user.get().strip()
    clave = self.entry_pass.get().strip()

    if not user or not clave:
      messagebox.showwarning("Campos vacíos", "Escribe tu usuario y contraseña.")
      return
    if user not in self.usuarios:
      messagebox.showerror("Error", "Ese usuario no existe. Créalo primero.")
      return
    if self.usuarios.get(user, {}).get("clave") != self.encriptar_clave(clave):
      messagebox.showerror("Error", "Contraseña incorrecta.")
      return

    self.asegurar_datos_usuario(user)
    self.guardar_usuarios()
    self.usuario_actual = user
    self.tema_actual = self.usuarios.get(user, {}).get(
        "tema", "🔮 Morado Obsidiana"
    )
    self.mostrar_pantalla_principal()

  def registrar_usuario(self):
    user = self.entry_user.get().strip()
    clave = self.entry_pass.get().strip()

    if len(user) < 3 or len(clave) < 4:
      messagebox.showwarning(
          "Datos muy cortos",
          "El usuario debe tener al menos 3 letras y la contraseña 4.",
      )
      return
    if user in self.usuarios:
      messagebox.showerror("Ocupado", "Ese nombre de usuario ya está en uso.")
      return

    self.usuarios[user] = {
        "clave": self.encriptar_clave(clave),
        "juegos": [],
        "amigos": [],
        "estado": "● En línea",
        "chats": {},
        "tema": "🔮 Morado Obsidiana",
    }
    self.guardar_usuarios()
    self.usuario_actual = user
    self.tema_actual = "🔮 Morado Obsidiana"
    messagebox.showinfo("¡Bienvenido!", f"Cuenta '{user}' creada con éxito.")
    self.mostrar_pantalla_principal()

  # ==========================================
  # PANTALLA 2: LAUNCHER COMPLETO
  # ==========================================
  def mostrar_pantalla_principal(self):
    self.limpiar_ventana()
    color_acento, color_hover = self.colores_tema()
    datos_user = self.usuarios.get(self.usuario_actual, {})

    sidebar = ctk.CTkFrame(
        self, width=250, corner_radius=0, fg_color=COLOR_PANEL
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    lbl_brand = ctk.CTkLabel(
        sidebar,
        text="🔮 OBSIDIAN",
        font=("Segoe UI", 20, "bold"),
        text_color=color_acento,
    )
    lbl_brand.pack(pady=(22, 10))

    perfil_box = ctk.CTkFrame(
        sidebar, fg_color=COLOR_TARJETA, corner_radius=10
    )
    perfil_box.pack(fill="x", padx=16, pady=(4, 14))

    nivel, xp, prog, total_min, medallas = self.calcular_progreso(
        self.usuario_actual
    )

    top_p = ctk.CTkFrame(perfil_box, fg_color="transparent")
    top_p.pack(fill="x", padx=12, pady=(10, 2))

    lbl_u = ctk.CTkLabel(
        top_p,
        text=f"👤 {self.usuario_actual}",
        font=("Segoe UI", 14, "bold"),
        text_color="#f4f4f5",
    )
    lbl_u.pack(side="left")

    lbl_nv = ctk.CTkLabel(
        top_p,
        text=f"NV. {nivel}",
        font=("Segoe UI", 11, "bold"),
        text_color=color_acento,
    )
    lbl_nv.pack(side="right")

    barra_xp = ctk.CTkProgressBar(
        perfil_box, height=6, progress_color=color_acento
    )
    barra_xp.pack(fill="x", padx=12, pady=(4, 2))
    barra_xp.set(prog)

    horas_txt = (
        f"{total_min} min"
        if total_min < 60
        else f"{round(total_min / 60, 1)} hrs"
    )
    lbl_xp = ctk.CTkLabel(
        perfil_box,
        text=f"XP: {xp}  •  Tiempo: {horas_txt}",
        font=("Segoe UI", 10),
        text_color="#a1a1aa",
    )
    lbl_xp.pack(anchor="w", padx=12, pady=(0, 6))

    if medallas:
      lbl_med = ctk.CTkLabel(
          perfil_box,
          text="  ".join(medallas),
          font=("Segoe UI", 10),
          text_color="#fbbf24",
      )
      lbl_med.pack(anchor="w", padx=12, pady=(0, 6))

    combo_estado = ctk.CTkOptionMenu(
        perfil_box,
        values=("● En línea", "🌙 Ausente", "⛔ No molestar", "🎮 Jugando"),
        height=26,
        font=("Segoe UI", 11),
        fg_color="#27272a",
        button_color="#3f3f46",
        command=self.cambiar_estado,
    )
    combo_estado.set(datos_user.get("estado", "● En línea"))
    combo_estado.pack(fill="x", padx=10, pady=(2, 10))

    btn_add = ctk.CTkButton(
        sidebar,
        text="+ Añadir Juego",
        height=40,
        corner_radius=8,
        font=("Segoe UI", 13, "bold"),
        fg_color=color_acento,
        hover_color=color_hover,
        text_color="#ffffff",
        command=self.abrir_modal_agregar_juego,
    )
    btn_add.pack(fill="x", padx=16, pady=(0, 14))

    lbl_cat_h = ctk.CTkLabel(
        sidebar,
        text="CATEGORÍAS",
        font=("Segoe UI", 10, "bold"),
        text_color="#71717a",
    )
    lbl_cat_h.pack(anchor="w", padx=18, pady=(4, 4))

    for cat in ("Todos", "⭐ Favoritos", "Acción", "Aventura", "Indie", "Multijugador"):
      activo = self.filtro_categoria == cat
      btn_cat = ctk.CTkButton()
          sidebar,
          text=f"  {cat}",
          anchor="w",

