import tkinter as tk
from tkinter import messagebox, filedialog, ttk

def troyano_red_demo():
    print("[!] Conectando al servidor C2...")
    return True

import dis, inspect, ast, os, re, json, urllib.request, math, zipfile

try:
    import pefile
    PEFILE_DISPONIBLE = True
except ImportError:
    PEFILE_DISPONIBLE = False

class UniversalForensicsSuite:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini-Ghidra Universal Forensics Suite v8.5 (PC + Mobile)")
        self.root.geometry("1300x880")
        self.root.configure(bg="#121212")
        self.pestañas_activas = {}
        self.origen_db_info = "Integrada (Respaldo)"
        self.ruta_db_usuario = os.path.expanduser("~/.config/mini-ghidra/rules.json")
        self.ruta_db_sistema = "/usr/share/mini-ghidra/rules.json"
        self.ruta_db_local = "rules.json"
        self.url_actualizacion_firmas = "file:///usr/share/mini-ghidra/rules.json"
        self.cargar_base_datos_firmas()
        self.crear_interfaz_principal()

    def cargar_base_datos_firmas(self):
        self.db_firmas = {
            "strings_peligrosos": [
                {"patron": "base64\\.b64decode|b64decode", "mensaje": "[⚠️] HEURÍSTICA: Base64 detectado."},
                {"patron": "exec\\s*\\(", "mensaje": "[🚨] CRÍTICO: Ejecución dinámica (exec)."},
                {"patron": "eval\\s*\\(", "mensaje": "[🚨] CRÍTICO: Evaluación dinámica (eval)."}
            ],
            "modulos_criticos": {
                "socket": "[!] COMPORTAMIENTO: Uso de Sockets.",
                "requests": "[!] COMPORTAMIENTO: Uso de Requests.",
                "urllib": "[!] COMPORTAMIENTO: Uso de Urllib.",
                "subprocess": "[⚠️] PROCESO: Creación de subprocesos.",
                "os": "[!] SISTEMA: Funciones os de bajo nivel."
            }
        }
        ruta = self.ruta_db_usuario if os.path.exists(self.ruta_db_usuario) else (self.ruta_db_sistema if os.path.exists(self.ruta_db_sistema) else self.ruta_db_local)
        if os.path.exists(ruta):
            try:
                with open(ruta, "r", encoding="utf-8") as f: self.db_firmas = json.load(f)
                self.origen_db_info = f"Archivo ({os.path.basename(ruta)})"
            except: pass

    def crear_interfaz_principal(self):
        frame_top = tk.Frame(self.root, bg="#121212")
        frame_top.pack(fill=tk.X, side=tk.TOP, padx=10, pady=5)
        lbl_info = tk.Label(frame_top, text="🎯 MINI-GHIDRA NATIVE HYBRID v8.5", fg="#00ffcc", bg="#121212", font=("Courier", 11, "bold"))
        lbl_info.pack(side=tk.LEFT)
        btn_update = tk.Button(frame_top, text="🔄 Actualizar Firmas", command=self.actualizar_firmas_desde_internet, bg="#ca9ee6", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_update.pack(side=tk.RIGHT, padx=5)
        btn_abrir = tk.Button(frame_top, text="📂 Analizar Target (.py / .exe / .apk)", command=self.abrir_archivo, bg="#007acc", fg="white", font=("Arial", 9, "bold"), bd=1)
        btn_abrir.pack(side=tk.RIGHT, padx=5)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#121212', borderwidth=0)
        style.configure('TNotebook.Tab', background='#1e1e1e', foreground='white', font=("Arial", 9))
        style.map('TNotebook.Tab', background=[('selected', '#007acc')], foreground=[('selected', 'white')])
        
        self.statusbar = tk.Frame(self.root, bg="#1e1e1e", bd=1, relief=tk.SUNKEN)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        pe_st = "PE: OK" if PEFILE_DISPONIBLE else "PE: FALTA"
        self.lbl_status = tk.Label(self.statusbar, text=f" [{pe_st}] [APK: MOTOR NATIVO ZIP] | DB: {self.origen_db_info}", fg="#b4b4b4", bg="#1e1e1e", font=("Arial", 9))
        self.lbl_status.pack(side=tk.LEFT, padx=5, pady=2)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.crear_nueva_pestaña("Sandbox Global", es_demo=True)

    def crear_nueva_pestaña(self, titulo, es_demo=False):
        tab_frame = tk.Frame(self.notebook, bg="#121212")
        self.notebook.add(tab_frame, text=titulo)
        tab_id = str(tab_frame)
        self.pestañas_activas[tab_id] = {
            "ruta": "Sandbox" if es_demo else titulo, "tipo": "PYTHON",
            "mapeo_functions": {"troyano_red_demo": troyano_red_demo} if es_demo else {},
            "lista_funciones": None, "txt_bytecode": None, "txt_codigo": None, "lbl_coincidencias": None, "entry_buscar": None
        }
        frame_main = tk.Frame(tab_frame, bg="#121212")
        frame_main.pack(fill=tk.BOTH, expand=True)
        frame_left = tk.Frame(frame_main, bg="#1e1e1e", width=250)
        frame_left.pack(fill=tk.Y, side=tk.LEFT, padx=(0, 10))
        frame_left.pack_propagate(False)
        lbl_func = tk.Label(frame_left, text="[ Estructura / Secciones ]", fg="#007acc", bg="#1e1e1e", font=("Courier", 10, "bold"))
        lbl_func.pack(anchor="w", padx=5, pady=5)
        lista_funcs = tk.Listbox(frame_left, bg="#121212", fg="white", selectbackground="#007acc", font=("Courier", 10), bd=0)
        lista_funcs.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        lista_funcs.bind("<<ListboxSelect>>", lambda e: self.analizar_seleccion(tab_id))
        self.pestañas_activas[tab_id]["lista_funciones"] = lista_funcs
        if es_demo: lista_funcs.insert(tk.END, "troyano_red_demo")
        
        frame_right = tk.Frame(frame_main, bg="#121212")
        frame_right.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)
        frame_search = tk.Frame(frame_right, bg="#121212")
        frame_search.pack(fill=tk.X, pady=(0, 5))
        lbl_buscar = tk.Label(frame_search, text="🔍 Buscar:", fg="white", bg="#121212", font=("Courier", 9, "bold"))
        lbl_buscar.pack(side=tk.LEFT)
        entry_buscar = tk.Entry(frame_search, bg="#1e1e1e", fg="white", insertbackground="white", font=("Courier", 10), bd=1, width=18)
        entry_buscar.pack(side=tk.LEFT, padx=5)
        self.pestañas_activas[tab_id]["entry_buscar"] = entry_buscar
        btn_buscar = tk.Button(frame_search, text="Buscar", command=lambda: self.buscar_texto(tab_id), bg="#1e1e1e", fg="#00ff00", font=("Arial", 9), bd=1)
        btn_buscar.pack(side=tk.LEFT, padx=5)
        lbl_coincidencias = tk.Label(frame_search, text="", fg="#fab387", bg="#121212", font=("Courier", 9))
        lbl_coincidencias.pack(side=tk.LEFT, padx=5)
        self.pestañas_activas[tab_id]["lbl_coincidencias"] = lbl_coincidencias
        
        btn_ioc = tk.Button(frame_search, text="🔥 Escaneo Heurístico", command=lambda: self.escanear_amenazas_db(tab_id), bg="#fab387", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_ioc.pack(side=tk.RIGHT, padx=5)
        
        lbl_byte = tk.Label(frame_right, text="[ Análisis Estructural / Estructura ZIP ]", fg="#00ff00", bg="#121212", font=("Courier", 10, "bold"))
        lbl_byte.pack(anchor="w")
        txt_bytecode = tk.Text(frame_right, bg="#121212", fg="#00ff00", font=("Courier", 10), height=14, bd=1, relief=tk.SOLID)
        txt_bytecode.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        txt_bytecode.tag_config("resaltado", background="#b4b400", foreground="black")
        txt_bytecode.tag_config("alerta_critica", foreground="#ff3333", font=("Courier", 10, "bold"))
        self.pestañas_activas[tab_id]["txt_bytecode"] = txt_bytecode
        
        lbl_cod = tk.Label(frame_right, text="[ Cadenas de Texto / URLs Detectadas en Dalvik DEX ]", fg="#007acc", bg="#121212", font=("Courier", 10, "bold"))
        lbl_cod.pack(anchor="w")
        txt_codigo = tk.Text(frame_right, bg="#121212", fg="white", font=("Courier", 10), height=12, bd=1, relief=tk.SOLID)
        txt_codigo.pack(fill=tk.BOTH, expand=True)
        txt_codigo.tag_config("critico", foreground="#ff3333", font=("Courier", 10, "bold"))
        txt_codigo.tag_config("advertencia", foreground="#ff9933", font=("Courier", 10, "bold"))
        self.pestañas_activas[tab_id]["txt_codigo"] = txt_codigo
        self.notebook.select(tab_frame)

    def buscar_texto(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        tab["txt_bytecode"].tag_remove("resaltado", "1.0", tk.END)
        palabra = tab["entry_buscar"].get().strip()
        if not palabra: return
        pos, cont, prim = "1.0", 0, None
        while True:
            pos = tab["txt_bytecode"].search(palabra, pos, stopindex=tk.END, nocase=True)
            if not pos: break
            if not prim: prim = pos
            fin = f"{pos}+{len(palabra)}c"
            tab["txt_bytecode"].tag_add("resaltado", pos, fin)
            pos = fin
            cont += 1
        tab["lbl_coincidencias"].config(text=f" Encontrados: {cont}" if cont > 0 else " Sin resultados")
        if prim: tab["txt_bytecode"].see(prim)

    def actualizar_firmas_desde_internet(self):
        try:
            req = urllib.request.Request(self.url_actualizacion_firmas, headers={'User-Agent': 'Mini-Ghidra-Client/8.5'})
            with urllib.request.urlopen(req, timeout=5) as r: dt = r.read().decode('utf-8')
            self.db_firmas = json.loads(dt)
            messagebox.showinfo("Éxito", "Firmas actualizadas por red.")
        except Exception as e: messagebox.showerror("Red", str(e))

    def analizar_seleccion(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        sel = tab["lista_funciones"].curselection()
        if not sel: return
        name = tab["lista_funciones"].get(sel)
        obj = tab["mapeo_functions"].get(name)
        tab["txt_bytecode"].delete("1.0", tk.END)
        tab["txt_codigo"].delete("1.0", tk.END)
        
        if tab["tipo"] in ["EXE", "APK"]:
            tab["txt_bytecode"].insert(tk.END, obj.get("header", ""))
            tab["txt_codigo"].insert(tk.END, obj.get("content", ""))
            pos = tab["txt_bytecode"].search("[🚨]", "1.0", stopindex=tk.END)
            if pos: tab["txt_bytecode"].tag_add("alerta_critica", f"{pos.split('.')}.0", f"{pos.split('.')}.end")
        else:
            if name == "[ Código Global / Raw Strings ]":
                tab["txt_bytecode"].insert(tk.END, "# Código global PC (Sin desensamblado).")
                tab["txt_codigo"].insert(tk.END, obj)
            else:
                if obj:
                    import io, sys
                    old = sys.stdout; sys.stdout = buf = io.StringIO()
                    dis.dis(obj if not isinstance(obj, str) else troyano_red_demo)
                    sys.stdout = old; tab["txt_bytecode"].insert(tk.END, buf.getvalue())
                    try: tab["txt_codigo"].insert(tk.END, inspect.getsource(obj))
                    except: tab["txt_codigo"].insert(tk.END, f"# Fuente de {name}")

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Híbrido PC/Móvil", "*.py *.exe *.apk"), ("Python", "*.py"), ("Windows PE", "*.exe"), ("Android APK", "*.apk")])
        if not ruta: return
        name_arc = os.path.basename(ruta)
        self.crear_nueva_pestaña(name_arc, es_demo=False)
        tab_id = self.notebook.select(); tab = self.pestañas_activas[tab_id]; tab["ruta"] = ruta
        
        # --- MOTOR 1: ANDROID APK (NATIVO COMPLETO) ---
        if ruta.lower().endswith(".apk"):
            tab["tipo"] = "APK"
            try:
                tab["lista_funciones"].delete(0, tk.END)
                tab["mapeo_functions"].clear()
                
                manifest_info = f"--- MANIFIESTO FORENSE NATIVO ANDROID ---\nArchivo Target: {name_arc}\n\n[ Estructura de Compresión Archivada ]\n"
                network_info = "--- IOCs DE RED CAPTURADOS EN EL BYTECODE (.DEX) ---\n"
                urls = set()
                
                # Descomprimir el APK nativamente como un archivo ZIP estructurado
                with zipfile.ZipFile(ruta, 'r') as z:
                    for f_name in z.namelist():
                        if f_name.endswith('.dex'):
                            manifest_info += f"  [✔] Componente de ejecución detectado: {f_name}\n"
                            # Leer el buffer binario crudo del DEX para extraer strings ASCII/UTF-8
                            dex_data = z.read(f_name)
                            # Regex forense de bajo nivel sobre strings crudas binarias
                            enlaces = re.findall(b'https?://[^\s\'"\x00-\x1f\x7f-\xff]+', dex_data)
                            for u in enlaces:
                                try: urls.add(u.decode('utf-8'))
                                except: pass
                
                if urls:
                    network_info += f"Se interceptaron {len(urls)} enlaces rígidos en el binario Dalvik:\n"
                    for u in urls:
                        if "google" not in u and "android.com" not in u:
                            network_info += f"  [🚨] URL EXTRAÑA (Fuera de Ecosistema): {u}\n"
                        else: network_info += f"  [✔] Enlace oficial: {u}\n"
                else: network_info += "No se detectaron firmas de red HTTP/HTTPS rígidas.\n"
                
                name_item = "Análisis: Estructura + DEX"
                tab["lista_funciones"].insert(tk.END, name_item)
                tab["mapeo_functions"][name_item] = {"header": manifest_info, "content": network_info}
                messagebox.showinfo("APK Analyzer", f"Paquete Android desarmado de forma nativa:\n{name_arc}")
            except Exception as e: messagebox.showerror("Error APK", str(e))
            
        # --- MOTOR 2: WINDOWS EXE ---
        elif ruta.lower().endswith(".exe"):
            if not PEFILE_DISPONIBLE: return
            tab["tipo"] = "EXE"
            try:
                pe = pefile.PE(ruta); tab["lista_funciones"].delete(0, tk.END); tab["mapeo_functions"].clear()
                tam_mb = os.path.getsize(ruta) / (1024 * 1024); ent = 0.0; es_pesado = tam_mb > 15.0
                
                if not es_pesado:
                    contadores = [0] * 256; total_bytes = 0
                    with open(ruta, "rb") as f:
                        while True:
                            bloque = f.read(65536)
                            if not bloque: break
                            total_bytes += len(bloque)
                            for byte in bloque: contadores[byte] += 1
                    if total_bytes > 0:
                        for c in contadores:
                            if c > 0: p = float(c) / total_bytes; ent -= p * math.log(p, 2)
                    if ent > 7.0: messagebox.showwarning("Alerta Crypter", f"¡ATENCIÓN!\n\nEntropía crítica de {ent:.4f}. Packer detectado.")

                for section in pe.sections:
                    sec_name = section.Name.decode('utf-8', errors='ignore').strip('\x00')
                    name_item = f"Sección PE: {sec_name}"
                    tab["lista_funciones"].insert(tk.END, name_item)
                    info_hdr = f"--- Cabecera Sección {sec_name} ---\nTamaño: {tam_mb:.2f} MB\n"
                    info_hdr += f"Entropía Total: [OMITIDA por Peso]" if es_pesado else f"Entropía Total: {ent:.4f} / 8.0000\n"
                    if not es_pesado and ent > 7.0: info_hdr += "[🚨] ADVERTENCIA: Binario altamente ofuscado."
                    
                    info_iat = f"--- Tabla de Importaciones de Windows (IAT) ---\n"
                    if hasattr(pe, 'DIRECTORY_ENTRY_IMPORT'):
                        for entry in pe.DIRECTORY_ENTRY_IMPORT:
                            info_iat += f"\nDLL: {entry.dll.decode('utf-8', errors='ignore')}\n"
                            for imp in entry.imports:
                                if imp.name: info_iat += f"  → API: {imp.name.decode('utf-8', errors='ignore')}\n"
                    tab["mapeo_functions"][name_item] = {"header": info_hdr, "content": info_iat}
                messagebox.showinfo("PE Analyzer", f"Estructura Windows extraída.")
            except Exception as e: messagebox.showerror("Error PE", str(e))
            
        # --- MOTOR 3: PYTHON SCRIPT ---
        else:
            tab["tipo"] = "PYTHON"
            try:
                with open(ruta, "r", encoding="utf-8") as f: cont = f.read()
                arbol = ast.parse(cont); tab["lista_funciones"].delete(0, tk.END); tab["mapeo_functions"].clear()
                tab["lista_funciones"].insert(tk.END, "[ Código Global / Raw Strings ]")
                tab["mapeo_functions"]["[ Código Global / Raw Strings ]"] = cont
                for nodo in ast.walk(arbol):
                    if isinstance(nodo, ast.FunctionDef):
                        tab["lista_funciones"].insert(tk.END, nodo.name)
                        try: src_f = ast.get_source_segment(cont, nodo)
                        except: src_f = f"# Fuente de {nodo.name}"
                        tab["mapeo_functions"][nodo.name] = src_f
                messagebox.showinfo("Secure Sandbox", f"Aislado: {name_arc}")
            except Exception as e: messagebox.showerror("Error", str(e))

    def escanear_amenazas_db(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        txt = tab["txt_codigo"].get("1.0", tk.END)
        alertas = []
        if tab["tipo"] == "EXE":
            if any(x in txt for x in ["VirtualAlloc", "WriteProcessMemory", "CreateRemoteThread"]): alertas.append("[🚨] CRÍTICO: Patrón de Inyección PE.")
        elif tab["tipo"] == "APK":
            if "[🚨]" in tab["txt_codigo"].get("1.0", tk.END): alertas.append("[🚨] CRÍTICO: Firmas de Red Exfiltradoras en APK.")
        else:
            for r in self.db_firmas.get("strings_peligrosos", []):
                if re.search(r["patron"], txt): alertas.append(r["mensaje"])
        messagebox.showinfo("Resultados", "=== REPORTE ===\n\n" + ("\n".join(alertas) if alertas else "[✔] Limpio."))

    def generar_reporte(self, tab_id): pass

if __name__ == "__main__":
    root = tk.Tk()
    app = UniversalForensicsSuite(root)
    root.mainloop()
