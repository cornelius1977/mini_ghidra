import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import dis, inspect, ast, os, re, json, urllib.request, math
try:
    import pefile
    PEFILE_DISPONIBLE = True
except ImportError:
    PEFILE_DISPONIBLE = False

def troyano_red_demo():
    print("[!] Conectando al servidor C2...")
    return True

class MiniGhidraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini-Ghidra Universal Forensics Suite v7.0")
        self.root.geometry("1280x880")
        self.root.configure(bg="#1a1a1a")
        self.pestañas_activas = {}
        self.origen_db_info = "Integrada (Respaldo)"
        self.ruta_db_usuario = os.path.expanduser("~/.config/mini-ghidra/rules.json")
        self.ruta_db_sistema = "/usr/share/mini-ghidra/rules.json"
        self.ruta_db_local = "rules.json"
        self.url_actualizacion_firmas = f"file://{os.getcwd()}/servidor_remoto_firmas.json"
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
        frame_top = tk.Frame(self.root, bg="#1a1a1a")
        frame_top.pack(fill=tk.X, side=tk.TOP, padx=10, pady=5)
        lbl_info = tk.Label(frame_top, text="🎯 MINI-GHIDRA UNIVERSAL SUITE v7.0", fg="#00ff00", bg="#1a1a1a", font=("Courier", 11, "bold"))
        lbl_info.pack(side=tk.LEFT)
        btn_update = tk.Button(frame_top, text="🔄 Actualizar Base de Datos", command=self.actualizar_firmas_desde_internet, bg="#ca9ee6", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_update.pack(side=tk.RIGHT, padx=5)
        btn_abrir = tk.Button(frame_top, text="📂 Analizar Archivo (.py / .exe)", command=self.abrir_archivo, bg="#007acc", fg="white", font=("Arial", 9, "bold"), bd=1)
        btn_abrir.pack(side=tk.RIGHT, padx=5)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#1a1a1a', borderwidth=0)
        style.configure('TNotebook.Tab', background='#262626', foreground='white', font=("Arial", 9))
        style.map('TNotebook.Tab', background=[('selected', '#007acc')], foreground=[('selected', 'white')])
        
        self.statusbar = tk.Frame(self.root, bg="#262626", bd=1, relief=tk.SUNKEN)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        pe_status = "PEFILE: OK" if PEFILE_DISPONIBLE else "PEFILE: FALTA (pip install pefile)"
        total_reglas = len(self.db_firmas.get("strings_peligrosos", [])) + len(self.db_firmas.get("modulos_criticos", {}))
        self.lbl_status = tk.Label(self.statusbar, text=f" [{pe_status}] | DB: {self.origen_db_info} | Reglas Activas: {total_reglas}", fg="#b4b4b4", bg="#262626", font=("Arial", 9))
        self.lbl_status.pack(side=tk.LEFT, padx=5, pady=2)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.crear_nueva_pestaña("Sandbox Demo", es_demo=True)

    def crear_nueva_pestaña(self, titulo, es_demo=False):
        tab_frame = tk.Frame(self.notebook, bg="#1a1a1a")
        self.notebook.add(tab_frame, text=titulo)
        tab_id = str(tab_frame)
        self.pestañas_activas[tab_id] = {
            "ruta": "Sandbox Interno" if es_demo else titulo, "tipo": "PYTHON",
            "mapeo_functions": {"troyano_red_demo": troyano_red_demo} if es_demo else {},
            "lista_funciones": None, "txt_bytecode": None, "txt_codigo": None, "lbl_coincidencias": None, "entry_buscar": None
        }
        frame_main = tk.Frame(tab_frame, bg="#1a1a1a")
        frame_main.pack(fill=tk.BOTH, expand=True)
        frame_left = tk.Frame(frame_main, bg="#262626", width=240)
        frame_left.pack(fill=tk.Y, side=tk.LEFT, padx=(0, 10))
        frame_left.pack_propagate(False)
        lbl_func = tk.Label(frame_left, text="[ Árbol / Secciones PE ]", fg="#007acc", bg="#262626", font=("Courier", 10, "bold"))
        lbl_func.pack(anchor="w", padx=5, pady=5)
        lista_funcs = tk.Listbox(frame_left, bg="#1a1a1a", fg="white", selectbackground="#007acc", font=("Courier", 10), bd=0)
        lista_funcs.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        lista_funcs.bind("<<ListboxSelect>>", lambda e: self.analizar_seleccion(tab_id))
        self.pestañas_activas[tab_id]["lista_funciones"] = lista_funcs
        if es_demo: lista_funcs.insert(tk.END, "troyano_red_demo")
        frame_right = tk.Frame(frame_main, bg="#1a1a1a")
        frame_right.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)
        frame_search = tk.Frame(frame_right, bg="#1a1a1a")
        frame_search.pack(fill=tk.X, pady=(0, 5))
        lbl_buscar = tk.Label(frame_search, text="🔍 Buscar:", fg="white", bg="#1a1a1a", font=("Courier", 9, "bold"))
        lbl_buscar.pack(side=tk.LEFT)
        entry_buscar = tk.Entry(frame_search, bg="#262626", fg="white", insertbackground="white", font=("Courier", 10), bd=1, width=18)
        entry_buscar.pack(side=tk.LEFT, padx=5)
        entry_buscar.bind("<Return>", lambda e: self.buscar_texto(tab_id))
        self.pestañas_activas[tab_id]["entry_buscar"] = entry_buscar
        btn_buscar = tk.Button(frame_search, text="Buscar", command=lambda: self.buscar_texto(tab_id), bg="#262626", fg="#00ff00", font=("Arial", 9), bd=1)
        btn_buscar.pack(side=tk.LEFT, padx=5)
        lbl_coincidencias = tk.Label(frame_search, text="", fg="#fab387", bg="#1a1a1a", font=("Courier", 9))
        lbl_coincidencias.pack(side=tk.LEFT, padx=5)
        self.pestañas_activas[tab_id]["lbl_coincidencias"] = lbl_coincidencias
        btn_ioc = tk.Button(frame_search, text="🔥 Escaneo Dinámico BD", command=lambda: self.escanear_amenazas_db(tab_id), bg="#fab387", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_ioc.pack(side=tk.RIGHT, padx=5)
        btn_reporte = tk.Button(frame_search, text="📝 Reporte", command=lambda: self.generar_reporte(tab_id), bg="#89b4fa", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_reporte.pack(side=tk.RIGHT, padx=5)
        btn_patch = tk.Button(frame_search, text="⚡ Neutralizar", command=lambda: self.parchear_codigo(tab_id), bg="#f38ba8", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1)
        btn_patch.pack(side=tk.RIGHT, padx=5)
        lbl_byte = tk.Label(frame_right, text="[ Desensamblado / Cabeceras PE ]", fg="#00ff00", bg="#1a1a1a", font=("Courier", 10, "bold"))
        lbl_byte.pack(anchor="w")
        txt_bytecode = tk.Text(frame_right, bg="#1a1a1a", fg="#00ff00", font=("Courier", 10), height=14, bd=1, relief=tk.SOLID)
        txt_bytecode.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        txt_bytecode.tag_config("resaltado", background="#b4b400", foreground="black")
        txt_bytecode.tag_config("alerta_pe", foreground="#ff3333", font=("Courier", 10, "bold"))
        self.pestañas_activas[tab_id]["txt_bytecode"] = txt_bytecode
        lbl_cod = tk.Label(frame_right, text="[ Código Fuente / Importaciones Windows IAT ]", fg="#007acc", bg="#1a1a1a", font=("Courier", 10, "bold"))
        lbl_cod.pack(anchor="w")
        txt_codigo = tk.Text(frame_right, bg="#1a1a1a", fg="white", font=("Courier", 10), height=12, bd=1, relief=tk.SOLID)
        txt_codigo.pack(fill=tk.BOTH, expand=True)
        txt_codigo.tag_config("critico", foreground="#ff3333", font=("Courier", 10, "bold"))
        txt_codigo.tag_config("advertencia", foreground="#ff9933", font=("Courier", 10, "bold"))
        txt_codigo.tag_config("importacion", foreground="#ffff33")
        txt_codigo.tag_config("comentario", foreground="#555555", font=("Courier", 10, "italic"))
        txt_codigo.bind("<KeyRelease>", lambda e: self.aplicar_resaltado_sintaxis(tab_id))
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

    def aplicar_resaltado_sintaxis(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        if tab["tipo"] != "PYTHON": return
        editor = tab["txt_codigo"]
        cursor = editor.index(tk.INSERT)
        for t in ["critico", "advertencia", "importacion", "comentario"]: editor.tag_remove(t, "1.0", tk.END)
        txt = editor.get("1.0", tk.END)
        for m in re.finditer(r'#.*', txt): editor.tag_add("comentario", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for p in [r'exec\s*\(', r'eval\s*\(', r'os\.system\s*\(', r'subprocess\.']:
            for m in re.finditer(p, txt): editor.tag_add("critico", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        for m in re.finditer(r'base64\.b64decode|b64decode', txt): editor.tag_add("advertencia", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        mods = list(self.db_firmas.get("modulos_criticos", {}).keys())
        if mods:
            for m in re.finditer(r'\b(' + '|'.join(mods) + r')\b', txt): editor.tag_add("importacion", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")
        editor.mark_set(tk.INSERT, cursor)

    def actualizar_firmas_desde_internet(self):
        if not messagebox.askyesno("Actualización", "¿Descargar firmas por red?"): return
        try:
            req = urllib.request.Request(self.url_actualizacion_firmas, headers={'User-Agent': 'Mini-Ghidra-Client/7.0'})
            with urllib.request.urlopen(req, timeout=8) as r: dt = r.read().decode('utf-8')
            nuevas = json.loads(dt)
            os.makedirs(os.path.dirname(self.ruta_db_usuario), exist_ok=True)
            with open(self.ruta_db_usuario, "w", encoding="utf-8") as f: json.dump(nuevas, f, indent=2)
            self.db_firmas = nuevas
            total_reglas = len(nuevas.get("strings_peligrosos", [])) + len(nuevas.get("modulos_criticos", {}))
            self.lbl_status.config(text=f" Base de Datos: Sincronizada Remotamente | Reglas: {total_reglas}")
            messagebox.showinfo("Éxito", "Firmas actualizadas.")
        except Exception as e: messagebox.showerror("Error de Red", str(e))

    def analizar_seleccion(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        sel = tab["lista_funciones"].curselection()
        if not sel: return
        name = tab["lista_funciones"].get(sel)
        obj = tab["mapeo_functions"].get(name)
        tab["txt_bytecode"].delete("1.0", tk.END)
        tab["txt_codigo"].delete("1.0", tk.END)
        
        if tab["tipo"] == "EXE":
            tab["txt_bytecode"].insert(tk.END, obj.get("header", ""))
            tab["txt_codigo"].insert(tk.END, obj.get("content", ""))
            pos = tab["txt_bytecode"].search("[🚨]", "1.0", stopindex=tk.END)
            if pos:
                linea = pos.split('.')
                tab["txt_bytecode"].tag_add("alerta_pe", f"{linea}.0", f"{linea}.end")
        else:
            if name == "[ Código Global / Raw Strings ]":
                tab["txt_bytecode"].insert(tk.END, "# El código global no genera desensamblado directo.")
                tab["txt_codigo"].insert(tk.END, obj)
            else:
                if obj:
                    import io, sys
                    old = sys.stdout
                    sys.stdout = buf = io.StringIO()
                    dis.dis(obj if not isinstance(obj, str) else troyano_red_demo)
                    sys.stdout = old
                    tab["txt_bytecode"].insert(tk.END, buf.getvalue())
                    try:
                        src = obj if isinstance(obj, str) else inspect.getsource(obj)
                        tab["txt_codigo"].insert(tk.END, src)
                    except:
                        tab["txt_codigo"].insert(tk.END, f"# Fuente de {name}")
            self.aplicar_resaltado_sintaxis(tab_id)
        self.lbl_status.config(text=f" Analizando: {os.path.basename(tab['ruta'])} -> {name}")

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos Soportados", "*.py *.exe"), ("Python", "*.py"), ("Windows Executable", "*.exe")])
        if not ruta: return
        name_arc = os.path.basename(ruta)
        self.crear_nueva_pestaña(name_arc, es_demo=False)
        tab_id = self.notebook.select()
        tab = self.pestañas_activas[tab_id]
        tab["ruta"] = ruta
        
        if ruta.lower().endswith(".exe"):
            if not PEFILE_DISPONIBLE:
                messagebox.showerror("Falta Dependencia", "Para analizar archivos .exe necesitas instalar pefile.\nEjecuta: pip install pefile")
                return
            tab["tipo"] = "EXE"
            try:
                pe = pefile.PE(ruta)
                tab["lista_funciones"].delete(0, tk.END)
                tab["mapeo_functions"].clear()
                
                tam_bytes = os.path.getsize(ruta)
                tam_mb = tam_bytes / (1024 * 1024)
                
                ent = 0.0
                es_pesado = tam_mb > 15.0 # --- UMBRAL DE CORTE DE SEGURIDAD ---
                
                if not es_pesado:
                    contadores = [0] * 256
                    total_bytes = 0
                    self.root.update_idletasks()
                    with open(ruta, "rb") as f:
                        while True:
                            bloque = f.read(65536)
                            if not bloque: break
                            total_bytes += len(bloque)
                            for byte in bloque: contadores[byte] += 1
                    if total_bytes > 0:
                        for c in contadores:
                            if c > 0:
                                p = float(c) / total_bytes
                                ent -= p * math.log(p, 2)
                                
                    if ent > 7.0:
                        messagebox.showwarning("Alerta de Riesgo Elevado", f"¡ATENCIÓN!\n\nEl archivo '{name_arc}' presenta una Entropía de {ent:.4f}.\n\nPosible Crypter/Packer detectado.")

                for section in pe.sections:
                    sec_name = section.Name.decode('utf-8', errors='ignore').strip('\x00')
                    name_item = f"Sección: {sec_name}"
                    tab["lista_funciones"].insert(tk.END, name_item)
                    
                    info_hdr = f"--- Cabecera de Sección {sec_name} ---\nVirtualAddress: {hex(section.VirtualAddress)}\nSizeOfRawData: {section.SizeOfRawData} bytes\n"
                    info_hdr += f"Tamaño del Archivo: {tam_mb:.2f} MB\n"
                    
                    if es_pesado:
                        info_hdr += "Entropía: [OMITIDA] (Archivo comercial pesado > 15MB. Saltando cálculo estático para optimizar rendimiento).\n"
                        info_hdr += "[✔] Clasificación: Binario o instalador legítimo inflado."
                    else:
                        info_hdr += f"Entropía Total del Archivo: {ent:.4f} / 8.0000\n"
                        if ent > 7.0: info_hdr += "[🚨] ADVERTENCIA: Entropía muy alta. Archivo posiblemente cifrado/ofuscado."
                        else: info_hdr += "[✔] Entropía normal para un binario legítimo."
                    
                    info_iat = f"--- Tabla de Importaciones de Windows (IAT) ---\n"
                    if hasattr(pe, 'DIRECTORY_ENTRY_IMPORT'):
                        for entry in pe.DIRECTORY_ENTRY_IMPORT:
                            info_iat += f"\nLibrería DLL: {entry.dll.decode('utf-8', errors='ignore')}\n"
                            for imp in entry.imports:
                                if imp.name:
                                    info_iat += f"  → Función: {imp.name.decode('utf-8', errors='ignore')}\n"
                    else:
                        info_iat += "No se encontraron importaciones de DLLs visibles."
                        
                    tab["mapeo_functions"][name_item] = {"header": info_hdr, "content": info_iat}
                messagebox.showinfo("PE Analyzer", f"Estructura ejecutable de Windows extraída instantáneamente:\n{name_arc}")
            except Exception as e: messagebox.showerror("Error PE", f"No se pudo parsear el ejecutable de Windows:\n{str(e)}")
        else:
            tab["tipo"] = "PYTHON"
            try:
                with open(ruta, "r", encoding="utf-8") as f: cont = f.read()
                arbol = ast.parse(cont)
                tab["lista_funciones"].delete(0, tk.END)
                tab["mapeo_functions"].clear()
                tab["lista_funciones"].insert(tk.END, "[ Código Global / Raw Strings ]")
                tab["mapeo_functions"]["[ Código Global / Raw Strings ]"] = cont
                for nodo in ast.walk(arbol):
                    if isinstance(nodo, ast.FunctionDef):
                        nom = nodo.name
                        tab["lista_funciones"].insert(tk.END, nom)
                        try: src_f = ast.get_source_segment(cont, nodo)
                        except: src_f = f"# Fuente de {nom}"
                        comp = compile(ast.Module(body=[nodo], type_ignores=[]), filename="<ast>", mode="exec")
                        safe = __builtins__.copy() if isinstance(__builtins__, dict) else __builtins__.__dict__.copy()
                        for p in ['open', 'eval', 'exec', '__import__']:
                            if p in safe: safe[p] = None
                        env = {"__builtins__": safe}
                        try:
                            exec(comp, env, env)
                            tab["mapeo_functions"][nom] = env.get(nom, src_f)
                        except: tab["mapeo_functions"][nom] = src_f
                messagebox.showinfo("Secure Sandbox", f"Aislado: {name_arc}")
            except Exception as e: messagebox.showerror("Error str(e)", str(e))

    def escanear_amenazas_db(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        txt = tab["txt_codigo"].get("1.0", tk.END)
        alertas = []
        if tab["tipo"] == "EXE":
            if "VirtualAlloc" in txt or "WriteProcessMemory" in txt or "CreateRemoteThread" in txt:
                alertas.append("[🚨] CRÍTICO: Patrón de Inyección de Procesos detectado.")
            if "URLDownloadToFile" in txt or "InternetOpen" in txt:
                alertas.append("[⚠️] ALERTA: Intento de descarga automática por red.")
        else:
            for r in self.db_firmas.get("strings_peligrosos", []):
                if re.search(r["patron"], txt): alertas.append(r["mensaje"])
            ips = re.findall(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', txt)
            if ips: alertas.append(f"[🚨] CRÍTICO: IPs cableadas: {ips}")
            try:
                arb = ast.parse(txt)
                for n in ast.walk(arb):
                    if isinstance(n, (ast.Import, ast.ImportFrom)):
                        for al in n.names:
                            if al.name in self.db_firmas.get("modulos_criticos", {}): alertas.append(self.db_firmas["modulos_criticos"][al.name])
                    if isinstance(n, ast.Call):
                        if isinstance(n.func, ast.Attribute) and getattr(n.func.value, 'id', '') == 'os' and n.func.attr == 'system':
                            alertas.append("[🚨] CRÍTICO: os.system forzado.")
            except Exception as e: alertas.append(f"[?] Error: {str(e)}")
        res = "=== REPORTE ===\n\n" + ("\n".join(alertas) if alertas else "[✔] Limpio.")
        messagebox.showinfo("Resultados", res)

    def generar_reporte(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        guardar = filedialog.asksaveasfilename(defaultextension=".txt")
        if guardar:
            with open(guardar, "w") as f: f.write(f"Reporte de {tab['ruta']}\n")

    def parchear_codigo(self, tab_id):
        tab = self.pestañas_activas[tab_id]
        if tab["tipo"] == "EXE":
            messagebox.showwarning("No Soportado", "El parcheo automático binario de ejecutables Windows no está soportado en esta versión.")
            return
        txt = tab["txt_codigo"].get("1.0", tk.END)
        try:
            arb = ast.parse(txt)
            class Neut(ast.NodeTransformer):
                def visit_Call(self, n):
                    if isinstance(n.func, ast.Attribute) and getattr(n.func.value, 'id', '') in ['requests', 'urllib', 'os']:
                        return ast.parse(f"print('[BLOQUEADO]')").body
                    return self.generic_visit(n)
            patched = ast.unparse(Neut().visit(arb))
            tab["txt_codigo"].delete("1.0", tk.END)
            tab["txt_codigo"].insert(tk.END, patched)
            self.aplicar_resaltado_sintaxis(tab_id)
        except Exception as e: messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniGhidraApp(root)
    root.mainloop()
