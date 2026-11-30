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

  def pantalla_login(self):
    self.limpiar()
    c1, c2 = self.colores()
    card = ctk.CTkFrame(self, width=370, height=455, corner_radius=16, fg_color=PANEL, border_width=1, border_color="#27272a")
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.pack_propagate(False)

    ctk.CTkLabel(card, text="🔮 OBSIDIAN", font=("Segoe UI", 26, "bold"), text_color=c1).pack(pady=(32, 2))
    ctk.CTkLabel(card, text="Inicia sesión o crea tu perfil gamer", font=("Segoe UI", 12), text_color="#a1a1aa").pack(pady=(0, 20))

    self.in_user = ctk.CTkEntry(card, placeholder_text="Usuario", width=270, height=40, fg_color=TARJETA)
    self.in_user.pack(pady=8)
    self.in_pass = ctk.CTkEntry(card, placeholder_text="Contraseña", show="•", width=270, height=40, fg_color=TARJETA)
    self.in_pass.pack(pady=8)

    ctk.CTkButton(card, text="Iniciar Sesión", width=270, height=42, font=("Segoe UI", 14, "bold"), fg_color=c1, hover_color=c2, command=self.login).pack(pady=(16, 8))
    ctk.CTkButton(card, text="Crear Cuenta Nueva", width=270, height=36, fg_color="transparent", border_width=1, border_color="#3f3f46", command=self.registro).pack(pady=4)
    ctk.CTkButton(card, text="🔑 Migrar / Recuperar por Hash", width=270, height=32, font=("Segoe UI", 11), fg_color="transparent", text_color=c1, hover_color=TARJETA, command=self.modal_migracion).pack(pady=(6, 0))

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

  def pantalla_principal(self):
    self.limpiar()
    c1, c2 = self.colores()
    datos = self.usuarios.get(self.usuario, {})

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

    ctk.CTkButton(side, text="🔄 Cambiar Cuenta", height=32, fg_color=c1, hover_color=c2, font=("Segoe UI", 12, "bold"), command=self.modal_cambiar_cuenta).pack(side="bottom", fill="x", padx=15, pady=(0, 6))
    ctk.CTkButton(side, text="Cerrar Sesión", height=32, fg_color=TARJETA, hover_color="#dc2626", command=self.logout).pack(side="bottom", fill="x", padx=15, pady=(0, 15))

    self.panel_amigos = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=PANEL)
    self.panel_amigos.pack(side="right", fill="y")
    self.panel_amigos.pack_propagate(False)
    self.dibujar_amigos()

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
      ctk.CTkButton(ca, text="💬", width=28, height=28, fg_color="#27272a", hover_color=c1, command=lambda x=a: self.modal_chat(x)).pack(side="left", padx=2)
      ctk.CTkButton(ca, text="✕", width=26, height=28, fg_color="transparent", hover_color="#dc2626", command=lambda x=a: self.del_amigo(x)).pack(side="right", padx=4)

  def add_amigo(self):
    am = self.in_amigo.get().strip()
    if not am or am == self.usuario or am not in self.usuarios:
      messagebox.showwarning("Aviso", "Usuario inválido o no encontrado.")
      return
    mis_a = self.usuarios.get(self.usuario, {}).setdefault("amigos", [])
    if am in mis_a:
      return
    mis_a.append(am)
    self.usuarios.get(am, {}).setdefault("amigos", []).append(self.usuario)
    self.guardar_db()
    self.pantalla_principal()

  def del_amigo(self, am):
    if self.usuario in self.usuarios and am in self.usuarios.get(self.usuario, {}).get("amigos", []):
      self.usuarios.get(self.usuario, {}).get("amigos", []).remove(am)
    if am in self.usuarios and self.usuario in self.usuarios.get(am, {}).get("amigos", []):
      self.usuarios.get(am, {}).get("amigos", []).remove(self.usuario)
    self.guardar_db()
    self.pantalla_principal()

  def modal_chat(self, amigo):
    c1, c2 = self.colores()
    clave = f"{min(self.usuario, amigo)}_{max(self.usuario, amigo)}"
    mod = ctk.CTkToplevel(self)
    mod.title(f"Chat • {amigo}")
    mod.geometry("420x460")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

    nva, _, _, _, _ = self.datos_nivel(amigo)
    j_am = ", ".join(j.get("nombre", "") for j in self.usuarios.get(amigo, {}).get("juegos", [])) or "Ninguno"
    ctk.CTkLabel(mod, text=f"👤 {amigo} (NV.{nva})", font=("Segoe UI", 17, "bold"), text_color=c1).pack(pady=(14, 2))
    ctk.CTkLabel(mod, text=f"Juegos: {j_am}", font=("Segoe UI", 11), text_color="#a1a1aa").pack(pady=(0, 8))

    box = ctk.CTkScrollableFrame(mod, fg_color=TARJETA, height=270)
    box.pack(fill="x", padx=18, pady=4)

    def pintar_msgs():
      for w in box.winfo_children():
        w.destroy()
      msgs = self.usuarios.get(self.usuario, {}).setdefault("chats", {}).get(clave, [])
      for m in msgs:
        mio = m.get("autor") == self.usuario
        b = ctk.CTkFrame(box, fg_color=c1 if mio else "#27272a", corner_radius=8)
        b.pack(anchor="e" if mio else "w", padx=6, pady=3)
        ctk.CTkLabel(b, text=f"{m.get('autor')} ({m.get('hora')}): {m.get('texto')}", font=("Segoe UI", 12), wraplength=260).pack(padx=8, pady=4)

    pintar_msgs()
    row = ctk.CTkFrame(mod, fg_color="transparent")
    row.pack(fill="x", padx=18, pady=10)
    in_m = ctk.CTkEntry(row, placeholder_text="Mensaje...", height=36, fg_color=TARJETA)
    in_m.pack(side="left", fill="x", expand=True, padx=(0, 6))

    def enviar():
      txt = in_m.get().strip()
      if not txt:
        return
      msg = {"autor": self.usuario, "texto": txt, "hora": datetime.now().strftime("%H:%M")}
      self.usuarios.get(self.usuario, {}).setdefault("chats", {}).setdefault(clave, []).append(msg)
      self.usuarios.get(amigo, {}).setdefault("chats", {}).setdefault(clave, []).append(msg)
      self.guardar_db()
      in_m.delete(0, "end")
      pintar_msgs()

    ctk.CTkButton(row, text="Enviar", width=75, height=36, fg_color=c1, hover_color=c2, command=enviar).pack(side="right")

  def dibujar_biblioteca(self):
    for w in self.area_juegos.winfo_children():
      w.destroy()
    c1, _ = self.colores()
    todos = self.usuarios.get(self.usuario, {}).get("juegos", [])
    if self.categoria == "Todos":
      lista = list(todos)
    elif self.categoria == "⭐ Favoritos":
      lista = [j for j in todos if j.get("favorito")]
    else:
      lista = [j for j in todos if j.get("categoria") == self.categoria]
    lista.sort(key=lambda x: not x.get("favorito", False))

    ctk.CTkLabel(self.area_juegos, text=f"{self.categoria} ({len(lista)})", font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(0, 14))
    if not lista:
      ctk.CTkLabel(self.area_juegos, text="No hay juegos aquí. ¡Añade el primero!", text_color="#71717a").pack(pady=60)
      return

    for j in lista:
      card = ctk.CTkFrame(self.area_juegos, fg_color=TARJETA, corner_radius=10)
      card.pack(fill="x", pady=5)
      fav = j.get("favorito", False)
      ctk.CTkButton(card, text="⭐" if fav else "☆", width=32, fg_color="transparent", text_color="#fbbf24" if fav else "#71717a", command=lambda x=j: self.toggle_fav(x)).pack(side="left", padx=(10, 4), pady=10)

      inf = ctk.CTkFrame(card, fg_color="transparent")
      inf.pack(side="left", fill="both", expand=True, padx=4, pady=8)
      ctk.CTkLabel(inf, text=j.get("nombre", ""), font=("Segoe UI", 15, "bold")).pack(anchor="w")
      m = j.get("minutos", 0)
      ctk.CTkLabel(inf, text=f"🏷 {j.get('categoria', 'Acción')} • ⏱ {m} min", font=("Segoe UI", 11), text_color=c1).pack(anchor="w")

      ctk.CTkButton(card, text="🗑", width=36, height=32, fg_color="#27272a", hover_color="#dc2626", command=lambda x=j: self.del_juego(x)).pack(side="right", padx=(4, 12))
      ctk.CTkButton(card, text="🎁", width=36, height=32, fg_color="#27272a", hover_color=c1, command=lambda x=j: self.modal_compartir_juego(x)).pack(side="right", padx=4)
      ctk.CTkButton(card, text="▶ JUGAR", width=100, height=32, font=("Segoe UI", 12, "bold"), fg_color="#10b981", hover_color="#059669", command=lambda x=j: self.jugar(x)).pack(side="right", padx=4)
        def toggle_fav(self, j):
    j["favorito"] = not j.get("favorito", False)
    self.guardar_db()
    self.dibujar_biblioteca()

  def modal_agregar(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Añadir Juego")
    mod.geometry("410x290")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

    rv = ctk.StringVar()
    rf = ctk.CTkFrame(mod, fg_color="transparent")
    rf.pack(fill="x", padx=22, pady=(22, 8))
    ctk.CTkEntry(rf, textvariable=rv, placeholder_text="Ruta del .exe...", height=34).pack(side="left", fill="x", expand=True, padx=(0, 6))

    def buscar():
      a = filedialog.askopenfilename(filetypes=(("Ejecutables", "*.exe"),))
      if a:
        rv.set(a)
        if not en.get():
          nom, _ = os.path.splitext(os.path.basename(a))
          en.insert(0, nom)

    ctk.CTkButton(rf, text="Explorar", width=75, height=34, fg_color=TARJETA, command=buscar).pack(side="right")
    en = ctk.CTkEntry(mod, placeholder_text="Nombre del juego", height=34)
    en.pack(fill="x", padx=22, pady=6)
    cc = ctk.CTkOptionMenu(mod, values=("Acción", "Aventura", "Indie", "Multijugador"), height=34, fg_color=TARJETA)
    cc.pack(fill="x", padx=22, pady=6)

    def guardar():
      if not os.path.exists(rv.get()) or not en.get().strip():
        return
      self.usuarios.get(self.usuario, {}).get("juegos", []).append({"nombre": en.get().strip(), "ruta": rv.get(), "categoria": cc.get(), "minutos": 0, "favorito": False})
      self.guardar_db()
      mod.destroy()
      self.pantalla_principal()

    ctk.CTkButton(mod, text="Guardar", height=38, font=("Segoe UI", 13, "bold"), fg_color=c1, hover_color=c2, command=guardar).pack(fill="x", padx=22, pady=16)

  def jugar(self, j):
    ruta = j.get("ruta", "")
    if not os.path.exists(ruta):
      messagebox.showerror("Error", "Archivo .exe no encontrado.")
      return

    def run():
      ini = time.time()
      try:
        subprocess.Popen(ruta, cwd=os.path.dirname(ruta)).wait()
      finally:
        j["minutos"] = j.get("minutos", 0) + max(1, int((time.time() - ini) / 60))
        self.guardar_db()
        self.after(0, self.pantalla_principal)

    threading.Thread(target=run, daemon=True).start()

  def del_juego(self, j):
    self.usuarios.get(self.usuario, {}).get("juegos", []).remove(j)
    self.guardar_db()
    self.pantalla_principal()

  def modal_cambiar_cuenta(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Cuentas Guardadas")
    mod.geometry("360x380")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

    ctk.CTkLabel(mod, text="🔄 Cambiar de Cuenta", font=("Segoe UI", 18, "bold"), text_color=c1).pack(pady=(18, 12))
    scroll = ctk.CTkScrollableFrame(mod, fg_color=TARJETA, height=210)
    scroll.pack(fill="x", padx=20, pady=4)

    for u in self.usuarios.keys():
      es_actual = u == self.usuario
      fila = ctk.CTkFrame(scroll, fg_color="#27272a" if es_actual else "transparent", corner_radius=8)
      fila.pack(fill="x", pady=3, padx=4)
      ctk.CTkLabel(fila, text=f"👤 {u}" + (" (Activa)" if es_actual else ""), font=("Segoe UI", 13, "bold" if es_actual else "normal")).pack(side="left", padx=10, pady=8)
      if not es_actual:
        ctk.CTkButton(fila, text="Entrar", width=65, height=28, fg_color=c1, hover_color=c2, command=lambda x=u: self.cambio_rapido(x, mod)).pack(side="right", padx=8)

    ctk.CTkButton(mod, text="+ Iniciar / Crear otra cuenta", height=36, fg_color=TARJETA, hover_color=c1, command=lambda: [mod.destroy(), self.logout()]).pack(fill="x", padx=20, pady=14)

  def cambio_rapido(self, nueva_cuenta, modal):
    modal.destroy()
    self.preparar_user(nueva_cuenta)
    self.usuario = nueva_cuenta
    self.tema = self.usuarios.get(nueva_cuenta, {}).get("tema", "🔮 Morado Obsidiana")
    self.pantalla_principal()

  def modal_compartir_juego(self, juego):
    otras = [u for u in self.usuarios.keys() if u != self.usuario]
    if not otras:
      messagebox.showinfo("Sin cuentas", "Crea otra cuenta primero para poder compartir juegos entre ellas.")
      return
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Compartir Juego")
    mod.geometry("360x240")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

    ctk.CTkLabel(mod, text=f"🎁 Compartir '{juego.get('nombre')}'", font=("Segoe UI", 16, "bold"), text_color=c1).pack(pady=(20, 8))
    ctk.CTkLabel(mod, text="Selecciona la cuenta destino:", font=("Segoe UI", 12), text_color="#a1a1aa").pack(pady=(0, 8))
    combo = ctk.CTkOptionMenu(mod, values=tuple(otras), height=36, fg_color=TARJETA)
    combo.pack(fill="x", padx=25, pady=6)

    def enviar_juego():
      destino = combo.get()
      copia = {"nombre": f"{juego.get('nombre')} (De {self.usuario})", "ruta": juego.get("ruta"), "categoria": juego.get("categoria", "Acción"), "minutos": 0, "favorito": False}
      self.usuarios.get(destino, {}).setdefault("juegos", []).append(copia)
      self.guardar_db()
      mod.destroy()
      messagebox.showinfo("¡Enviado!", f"Juego compartido con la cuenta '{destino}'.")

    ctk.CTkButton(mod, text="Enviar Juego", height=38, font=("Segoe UI", 13, "bold"), fg_color=c1, hover_color=c2, command=enviar_juego).pack(fill="x", padx=25, pady=16)

  def modal_migracion(self):
    c1, c2 = self.colores()
    mod = ctk.CTkToplevel(self)
    mod.title("Migración y Recuperación")
    mod.geometry("440x360")
    mod.configure(fg_color=PANEL)
    mod.grab_set()

    ctk.CTkLabel(mod, text="🔑 Migrar / Recuperar Cuenta", font=("Segoe UI", 18, "bold"), text_color=c1).pack(pady=(18, 6))
    ctk.CTkLabel(mod, text="1. Abre 'obsidian_cuentas.json' de tu carpeta anterior.\n2. Copia el código largo de \"clave\" de tu usuario.\n3. Pégalo aquí abajo para entrar sin perder tus juegos.", font=("Segoe UI", 11), text_color="#a1a1aa", justify="left").pack(padx=22, pady=(0, 12))

    in_u = ctk.CTkEntry(mod, placeholder_text="Tu nombre de usuario exacto", height=36, fg_color=TARJETA)
    in_u.pack(fill="x", padx=25, pady=5)
    in_h = ctk.CTkEntry(mod, placeholder_text="Pega aquí tu clave hasheada (SHA-256)...", height=36, fg_color=TARJETA)
    in_h.pack(fill="x", padx=25, pady=5)
    in_nueva = ctk.CTkEntry(mod, placeholder_text="Nueva contraseña (opcional)", show="•", height=36, fg_color=TARJETA)
    in_nueva.pack(fill="x", padx=25, pady=5)

    def ejecutar_migracion():
      u = in_u.get().strip()
      h = in_h.get().strip().replace('"', '').replace(',', '')
      nueva = in_nueva.get().strip()
      if u not in self.usuarios:
        messagebox.showerror("No encontrado", "Ese usuario no existe en 'obsidian_cuentas.json'.", parent=mod)
        return
      if self.usuarios.get(u, {}).get("clave") != h:
        messagebox.showerror("Hash inválido", "El código hash no coincide con la clave guardada.", parent=mod)
        return
      if len(nueva) >= 4:
        self.usuarios[u]["clave"] = self.hash_clave(nueva)
      self.preparar_user(u)
      self.guardar_db()
      self.usuario = u
      self.tema = self.usuarios.get(u, {}).get("tema", "🔮 Morado Obsidiana")
      mod.destroy()
      messagebox.showinfo("¡Cuenta Migrada!", f"Bienvenido de vuelta, {u}. Todos tus juegos fueron restaurados.")
      self.pantalla_principal()
      ctk.CTkButton(mod, text="Restaurar y Entrar", height=40, font=("Segoe UI", 13, "bold"), fg_color=c1, hover_color=c2, command=ejecutar_migracion).pack(fill="x", padx=25, pady=(14, 10))


if __name__ == "__main__":
  ObsidianLauncher().mainloop()
