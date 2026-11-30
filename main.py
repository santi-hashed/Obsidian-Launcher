import hashlib
import json
import os
import subprocess
from tkinter import filedialog, messagebox
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

ARCHIVO_USUARIOS = "obsidian_cuentas.json"

# Paleta Obsidian UI
COLOR_FONDO = "#09090b"
COLOR_PANEL = "#121217"
COLOR_TARJETA = "#1c1c24"
COLOR_MORADO = "#a855f7"
COLOR_MORADO_HOVER = "#9333ea"
COLOR_JUGAR = "#10b981"
COLOR_JUGAR_HOVER = "#059669"


class ObsidianLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()

    self.title("Obsidian Launcher")
    self.geometry("1160x660")
    self.minsize(950, 560)
    self.configure(fg_color=COLOR_FONDO)

    self.usuarios = self.cargar_usuarios()
    self.usuario_actual = None

    self.mostrar_pantalla_login()

  # ==========================================
  # GESTIÓN DE CUENTAS Y DATOS
  # ==========================================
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

  # ==========================================
  # PANTALLA 1: LOGIN Y REGISTRO
  # ==========================================
  def mostrar_pantalla_login(self):
    self.limpiar_ventana()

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

    ctk.CTkLabel(
        card,
        text="🔮 OBSIDIAN",
        font=("Segoe UI", 26, "bold"),
        text_color=COLOR_MORADO,
    ).pack(pady=(35, 2))

    ctk.CTkLabel(
        card,
        text="Inicia sesión o crea tu cuenta gamer",
        font=("Segoe UI", 12),
        text_color="#a1a1aa",
    ).pack(pady=(0, 25))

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

    ctk.CTkButton(
        card,
        text="Iniciar Sesión",
        width=280,
        height=42,
        corner_radius=8,
        font=("Segoe UI", 14, "bold"),
        fg_color=COLOR_MORADO,
        hover_color=COLOR_MORADO_HOVER,
        text_color="#ffffff",
        command=self.iniciar_sesion,
    ).pack(pady=(20, 10))

    ctk.CTkButton(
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
    ).pack(pady=4)

  def iniciar_sesion(self):
    user = self.entry_user.get().strip()
    clave = self.entry_pass.get().strip()

    if not user or not clave:
      messagebox.showwarning("Campos vacíos", "Escribe tu usuario y contraseña.")
      return

    if user not in self.usuarios:
      messagebox.showerror("Error", "Ese usuario no existe. Créalo primero.")
      return

    if self.usuarios[user]["clave"] != self.encriptar_clave(clave):
      messagebox.showerror("Error", "Contraseña incorrecta.")
      return

    # Asegurar compatibilidad con cuentas creadas antes del sistema de amigos
    if "amigos" not in self.usuarios[user]:
      self.usuarios[user]["amigos"] = []
    if "estado" not in self.usuarios[user]:
      self.usuarios[user]["estado"] = "En línea"
    self.guardar_usuarios()

    self.usuario_actual = user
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
        "estado": "En línea",
    }
    self.guardar_usuarios()
    self.usuario_actual = user
    messagebox.showinfo("¡Bienvenido!", f"Cuenta '{user}' creada con éxito.")
    self.mostrar_pantalla_principal()

  # ==========================================
  # PANTALLA 2: LAUNCHER + SISTEMA DE AMIGOS
  # ==========================================
  def mostrar_pantalla_principal(self):
    self.limpiar_ventana()

    # 1. BARRA LATERAL IZQUIERDA (PERFIL Y ACCIONES)
    sidebar = ctk.CTkFrame(
        self, width=230, corner_radius=0, fg_color=COLOR_PANEL
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    ctk.CTkLabel(
        sidebar,
        text="🔮 OBSIDIAN",
        font=("Segoe UI", 20, "bold"),
        text_color=COLOR_MORADO,
    ).pack(pady=(28, 2))

    perfil_box = ctk.CTkFrame(
        sidebar, fg_color=COLOR_TARJETA, corner_radius=10
    )
    perfil_box.pack(fill="x", padx=18, pady=(18, 18))

    ctk.CTkLabel(
        perfil_box,
        text=f"👤  {self.usuario_actual}",
        font=("Segoe UI", 14, "bold"),
        text_color="#f4f4f5",
    ).pack(anchor="w", padx=12, pady=(10, 2))

    # Selector de estado personal
    estado_actual = self.usuarios[self.usuario_actual].get(
        "estado", "En línea"
    )
    combo_estado = ctk.CTkOptionMenu(
        perfil_box,
        values=["● En línea", "🌙 Ausente", "⛔ No molestar", "🎮 Jugando"],
        height=26,
        font=("Segoe UI", 11),
        fg_color="#27272a",
        button_color="#3f3f46",
        command=self.cambiar_estado,
    )
    combo_estado.set(estado_actual)
    combo_estado.pack(fill="x", padx=10, pady=(4, 10))

    ctk.CTkButton(
        sidebar,
        text="+ Añadir Juego",
        height=40,
        corner_radius=8,
        font=("Segoe UI", 13, "bold"),
        fg_color=COLOR_MORADO,
        hover_color=COLOR_MORADO_HOVER,
        text_color="#ffffff",
        command=self.agregar_juego,
    ).pack(fill="x", padx=18)

    ctk.CTkButton(
        sidebar,
        text="Cerrar Sesión",
        height=36,
        corner_radius=8,
        font=("Segoe UI", 12),
        fg_color=COLOR_TARJETA,
        hover_color="#dc2626",
        text_color="#e4e4e7",
        command=self.cerrar_sesion,
    ).pack(side="bottom", fill="x", padx=18, pady=20)

    # 2. PANEL DERECHO DE AMIGOS
    self.panel_amigos = ctk.CTkFrame(
        self, width=250, corner_radius=0, fg_color=COLOR_PANEL
    )
    self.panel_amigos.pack(side="right", fill="y")
    self.panel_amigos.pack_propagate(False)
    self.renderizar_panel_amigos()

    # 3. ÁREA CENTRAL DE JUEGOS
    self.main_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
    self.main_frame.pack(
        side="left", fill="both", expand=True, padx=22, pady=22
    )
    self.renderizar_biblioteca()

  def cambiar_estado(self, nuevo_estado):
    self.usuarios[self.usuario_actual]["estado"] = nuevo_estado
    self.guardar_usuarios()

  # ==========================================
  # FUNCIONES DEL SISTEMA DE AMIGOS
  # ==========================================
  def renderizar_panel_amigos(self):
    for w in self.panel_amigos.winfo_children():
      w.destroy()

    amigos = self.usuarios[self.usuario_actual].get("amigos", [])

    ctk.CTkLabel(
        self.panel_amigos,
        text=f"👥 AMIGOS ({len(amigos)})",
        font=("Segoe UI", 13, "bold"),
        text_color="#a1a1aa",
    ).pack(anchor="w", padx=18, pady=(25, 10))

    # Buscador / Añadir amigo
    add_box = ctk.CTkFrame(self.panel_amigos, fg_color="transparent")
    add_box.pack(fill="x", padx=15, pady=(0, 15))

    self.entry_amigo = ctk.CTkEntry(
        add_box,
        placeholder_text="Usuario amigo...",
        height=34,
        fg_color=COLOR_TARJETA,
        border_color="#3f3f46",
    )
    self.entry_amigo.pack(side="left", fill="x", expand=True, padx=(0, 6))

    ctk.CTkButton(
        add_box,
        text="+",
        width=36,
        height=34,
        font=("Segoe UI", 16, "bold"),
        fg_color=COLOR_MORADO,
        hover_color=COLOR_MORADO_HOVER,
        command=self.agregar_amigo,
    ).pack(side="right")

    lista_scroll = ctk.CTkScrollableFrame(
        self.panel_amigos, fg_color="transparent"
    )
    lista_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    if not amigos:
      ctk.CTkLabel(
          lista_scroll,
          text="Aún no tienes amigos.\nEscribe su usuario arriba para agregarlo.",
          font=("Segoe UI", 11),
          text_color="#71717a",
      ).pack(pady=30)
      return

    for amigo in amigos:
      if amigo not in self.usuarios:
        continue
      datos_amigo = self.usuarios[amigo]
      cant_juegos = len(datos_amigo.get("juegos", []))
      estado_amigo = datos_amigo.get("estado", "● En línea")

      card_a = ctk.CTkFrame(
          lista_scroll, fg_color=COLOR_TARJETA, corner_radius=8
      )
      card_a.pack(fill="x", pady=4, padx=4)

      info_a = ctk.CTkFrame(card_a, fg_color="transparent")
