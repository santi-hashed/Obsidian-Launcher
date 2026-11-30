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

ARCHIVO_DB = "obsidian_cuentas.json"
FONDO, PANEL, TARJETA = "#09090b", "#121217", "#1c1c24"
TEMAS = {
    "🔮 Morado Obsidiana": ("#a855f7", "#9333ea"),
    "💎 Azul Diamante": ("#38bdf8", "#0284c7"),
    "🌿 Verde Esmeralda": ("#10b981", "#059669"),
    "🔥 Rojo Carmesí": ("#ef4444", "#dc2626"),
}


class ObsidianLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("Obsidian Launcher")
    self.geometry("1200x680")
    self.configure(fg_color=FONDO)
    self.usuarios = self.cargar_db()
    self.usuario = None
    self.categoria = "Todos"
    self.tema = "🔮 Morado Obsidiana"
    self.pantalla_login()

  def cargar_db(self):
    if os.path.exists(ARCHIVO_DB):
      try:
        with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
          return json.load(f)
      except Exception:
        return {}
    return {}

  def guardar_db(self):
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
      json.dump(self.usuarios, f, indent=4, ensure_ascii=False)

  def hash_clave(self, txt):
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()

  def limpiar(self):
    for w in self.winfo_children():
      w.destroy()

  def colores(self):
    return TEMAS.get(self.tema, ("#a855f7", "#9333ea"))

  def preparar_user(self, u):
    d = self.usuarios.get(u, {})
    d.setdefault("juegos", [])
    d.setdefault("amigos", [])
    d.setdefault("estado", "● En línea")
    d.setdefault("chats", {})
    d.setdefault("tema", "🔮 Morado Obsidiana")
    for j in d.get("juegos", []):
      j.setdefault("minutos", 0)
      j.setdefault("favorito", False)
      j.setdefault("categoria", "Acción")

  def datos_nivel(self, u):
    d = self.usuarios.get(u, {})
    juegos, amigos = d.get("juegos", []), d.get("amigos", [])
    mins = sum(j.get("minutos", 0) for j in juegos)
    xp = len(juegos) * 50 + len(amigos) * 40 + mins * 2
    nv = (xp // 150) + 1
    prog = (xp % 150) / 150.0
    meds = []
    if len(juegos) >= 1:
      meds.append("🎮 Gamer")
    if len(juegos) >= 5:
      meds.append("📚 Coleccionista")
    if len(amigos) >= 1:
      meds.append("🤝 Sociable")
    if mins >= 60:
      meds.append("⏱ Veterano")
    return nv, xp, prog, mins, meds

  # --- PANTALLA LOGIN ---
  def pantalla_login(self):
    self.limpiar()
    c1, c2 = self.colores()
    card = ctk.CTkFrame(self, width=370, height=420, corner_radius=16, fg_color=PANEL, border_width=1, border_color="#27272a")
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    ctk.CTkLabel(card, text="🔮 OBSIDIAN", font=("Segoe UI", 26, "bold"), text_color=c1).pack(pady=(35, 2))
    ctk.CTkLabel(card, text="Inicia sesión o crea tu perfil gamer", font=("Segoe UI", 12), text_color="#a1a1aa").pack(pady=(0, 22))

    self.in_user = ctk.CTkEntry(card, placeholder_text="Usuario", width=270, height=40, fg_color=TARJETA)
    self.in_user.pack(pady=8)
    self.in_pass = ctk.CTkEntry(card, placeholder_text="Contraseña", show="•", width=270, height=40, fg_color=TARJETA)
    self.in_pass.pack(pady=8)

    ctk.CTkButton(card, text="Iniciar Sesión", width=270, height=42, font=("Segoe UI", 14, "bold"), fg_color=c1, hover_color=c2, command=self.login).pack(pady=(18, 10))
    ctk.CTkButton(card, text="Crear Cuenta Nueva", width=270, height=38, fg_color="transparent", border_width=1, border_color="#3f3f46", command=self.registro).pack()

  def login(self):
    u, p = self.in_user.get().strip(), self.in_pass.get().strip()
    if u not in self.usuarios or self.usuarios.get(u, {}).get("clave") != self.hash_clave(p):
      messagebox.showerror("Error", "Usuario o contraseña incorrectos.")
      return
    self.preparar_user(u)
    self.guardar_db()
    self.usuario = u
    self.tema = self.usuarios.get(u, {}).get("tema", "🔮 Morado Obsidiana")
    self.pantalla_principal()

  def registro(self):
    u, p = self.in_user.get().strip(), self.in_pass.get().strip()
    if len(u) < 3 or len(p) < 4:
      messagebox.showwarning("Aviso", "Usuario mínimo 3 letras y contraseña 4.")
      return
    if u in self.usuarios:
      messagebox.showerror("Error", "Ese usuario ya existe.")
      return
    self.usuarios[u] = {"clave": self.hash_clave(p), "juegos": [], "amigos": [], "estado": "● En línea", "chats": {}, "tema": "🔮 Morado Obsidiana"}
    self.guardar_db()
    self.usuario = u
    self.pantalla_principal()

  # --- PANTALLA PRINCIPAL ---
  def pantalla_principal(self):
    self.limpiar()
    c1, c2 = self.colores()
    datos = self.usuarios.get(self.usuario, {})

    # Sidebar Izquierdo
    side = ctk.CTkFrame(self, width=245, corner_radius=0, fg_color=PANEL)
    side.pack(side="left", fill="y")
    side.pack_propagate(False)

    ctk.CTkLabel(side, text="🔮 OBSIDIAN", font=("Segoe UI", 20, "bold"), text_color=c1).pack(pady=(20, 10))

    p_box = ctk.CTkFrame(side, fg_color=TARJETA, corner_radius=10)
    p_box.pack(fill="x", padx=15, pady=(2, 12))
    nv, xp, prog, mins, meds = self.datos_nivel(self.usuario)

    top_p = ctk.CTkFrame(p_box, fg_color="transparent")
    top_p.pack(fill="x", padx=12, pady=(8, 2))
    ctk.CTkLabel(top_p, text=f"👤 {self.usuario}", font=("Segoe UI", 14, "bold")).pack(side="left")
    ctk.CTkLabel(top_p, text=f"NV.{nv}", font=("Segoe UI", 11, "bold"), text_color=c1).pack(side="right")

    bar = ctk.CTkProgressBar(p_box, height=6, progress_color=c1)
    bar.pack(fill="x", padx=12, pady=4)
    bar.set(prog)

    t_str = f"{mins}m" if mins < 60 else f"{round(mins / 60, 1)}h"
    ctk.CTkLabel(p_box, text=f"XP: {xp} • Tiempo: {t_str}", font=("Segoe UI", 10), text_color="#a1a1aa").pack(anchor="w", padx=12)
    if meds:
      ctk.CTkLabel(p_box, text=" ".join(meds), font=("Segoe UI", 10), text_color="#fbbf24").pack(anchor="w", padx=12, pady=(2, 0))

    c_est = ctk.CTkOptionMenu(p_box, values=("● En línea", "🌙 Ausente", "⛔ Ocupado", "🎮 Jugando"), height=26, font=("Segoe UI", 11), fg_color="#27272a", command=self.set_estado)
    c_est.set(datos.get("estado", "● En línea"))
    c_est.pack(fill="x", padx=10, pady=8)

    ctk.CTkButton(side, text="+ Añadir Juego", height=38, font=("Segoe UI", 13, "bold"), fg_color=c1, hover_color=c2, command=self.modal_agregar).pack(fill="x", padx=15, pady=(0, 12))

    ctk.CTkLabel(side, text="CATEGORÍAS", font=("Segoe UI", 10, "bold"), text_color="#71717a").pack(anchor="w", padx=18, pady=(2, 4))
    for cat in ("Todos", "⭐ Favoritos", "Acción", "Aventura", "Indie", "Multijugador"):
      act = self.categoria == cat
      ctk.CTkButton(side, text=f"  {cat}", anchor="w", height=28, fg_color=TARJETA if act else "transparent", text_color=c1 if act else "#a1a1aa", command=lambda c=cat: self.set_cat(c)).pack(fill="x", padx=14, pady=1)

    ctk.CTkLabel(side, text="TEMA", font=("Segoe UI", 10, "bold"), text_color="#71717a").pack(anchor="w", padx=18, pady=(12, 4))
    c_tema = ctk.CTkOptionMenu(side, values=tuple(TEMAS.keys()), height=28, font=("Segoe UI", 11), fg_color=TARJETA, button_color=c1, command=self.set_tema)
    c_tema.set(self.tema)
    c_tema.pack(fill="x", padx=15)

    ctk.CTkButton(side, text="Cerrar Sesión", height=32, fg_color=TARJETA, hover_color="#dc2626", command=self.logout).pack(side="bottom", fill="x", padx=15, pady=15)

    # Panel Derecho Amigos
    self.panel_amigos = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=PANEL)
    self.panel_amigos.pack(side="right", fill="y")
    self.panel_amigos.pack_propagate(False)
    self.dibujar_amigos()

    # Área Central Biblioteca
    self.area_juegos = ctk.CTkScrollableFrame(self, fg_color="transparent")
    self.area_juegos.pack(side="left", fill="both", expand=True, padx=20, pady=20)
    self.dibujar_biblioteca()

  def set_estado(self, v):
    self.usuarios.get(self.usuario, {})["estado"] = v
    self.guardar_db()

  def set_cat(self, c):
    self.categoria = c
    self.pantalla_principal()

  def set_tema(self, t):
    self.tema = t
    self.usuarios.get(self.usuario, {})["tema"] = t
    self.guardar_db()
    self.pantalla_principal()

  def logout(self):
    self.usuario = None
    self.pantalla_login()

  # --- AMIGOS Y CHAT ---
  def dibujar_amigos(self):
    for w in self.panel_amigos.winfo_children():
      w.destroy()
    c1, c2 = self.colores()
    amigos = self.usuarios.get(self.usuario, {}).get("amigos", [])
    ctk.CTkLabel(self.panel_amigos, text=f"👥 AMIGOS ({len(amigos)})", font=("Segoe UI", 13, "bold"), text_color="#a1a1aa").pack(anchor="w", padx=16, pady=(20, 10))

    row_a = ctk.CTkFrame(self.panel_amigos, fg_color="transparent")
    row_a.pack(fill="x", padx=14, pady=(0, 12))
    self.in_amigo = ctk.CTkEntry(row_a, placeholder_text="Usuario amigo...", height=32, fg_color=TARJETA)
    self.in_amigo.pack(side="left", fill="x", expand=True, padx=(0, 6))
    ctk.CTkButton(row_a, text="+", width=34, height=32, font=("Segoe UI", 15, "bold"), fg_color=c1, hover_color=c2, command=self.add_amigo).pack(side="right")

    scroll_a = ctk.CTkScrollableFrame(self.panel_amigos, fg_color="transparent")
    scroll_a.pack(fill="both", expand=True, padx=10)
    for a in amigos:
      if a not in self.usuarios:
        continue
      da = self.usuarios.get(a, {})
      ca = ctk.CTkFrame(scroll_a, fg_color=TARJETA, corner_radius=8)
      ca.pack(fill="x", pady=4)
      ia = ctk.CTkFrame(ca, fg_color="transparent")
      ia.pack(side="left", fill="both", expand=True, padx=10, pady=6)
      ctk.CTkLabel(ia, text=a, font=("Segoe UI", 13, "bold")).pack(anchor="w")
      ctk.CTkLabel(ia, text=f"{da.get('estado', '● En línea')} • {len(da.get('juegos', []))} juegos", font=("Segoe UI", 10), text_color="#a1a1aa").pack(anchor="w")
      if __name__ == "__main__":
  ObsidianLauncher().mainloop()

