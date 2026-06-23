import tkinter as tk
from tkinter import messagebox, filedialog
import dis
import inspect
import ast
import os

# --- CÓDIGO DE PRUEBA: SIMULACIÓN DE TROYANO DE RED ---
def troyano_red_demo():
    print("[!] Conectando al servidor C2...")
    # Simulación de llamadas de red peligrosas que queremos neutralizar
    import requests
    import urllib.request
    
    requests.get("http://servidor-malicioso-c2.com")
    urllib.request.urlopen("http://sitio-atque.com")
    print("[!] Fin de la transmisión.")
    return True

class MiniGhidraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini-Ghidra Python (Forense + Escritura + Filtro Red)")
        self.root.geometry("1100x720")
        self.root.configure(bg="#1a1a1a")
        
        self.ruta_archivo_actual = None
        self.mapeo_functions = {"troyano_red_demo": troyano_red_demo}
        self.crear_interfaz()

    def crear_interfaz(self):
        frame_top = tk.Frame(self.root, bg="#1a1a1a")
        frame_top.pack(fill=tk.X, side=tk.TOP, padx=10, pady=5)
        
        lbl_info = tk.Label(frame_top, text="🎯 MINI-GHIDRA + WRITER | Neutralizador de Red y Sistema", 
                            fg="#00ff00", bg="#1a1a1a", font=("Courier", 11, "bold"))
        lbl_info.pack(side=tk.LEFT)

        btn_abrir = tk.Button(frame_top, text="📂 Abrir Archivo .py", command=self.abrir_archivo,
                              bg="#007acc", fg="white", font=("Arial", 9, "bold"), bd=1)
        btn_abrir.pack(side=tk.RIGHT, padx=5)

        frame_main = tk.Frame(self.root, bg="#1a1a1a")
        frame_main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        frame_left = tk.Frame(frame_main, bg="#262626", width=250)
        frame_left.pack(fill=tk.Y, side=tk.LEFT, padx=(0, 10))
        frame_left.pack_propagate(False) 
        
        lbl_func = tk.Label(frame_left, text="[ Funciones ]", fg="#007acc", bg="#262626", font=("Courier", 10, "bold"))
        lbl_func.pack(anchor="w", padx=5, pady=5)
        
        self.lista_funciones = tk.Listbox(frame_left, bg="#1a1a1a", fg="white", 
                                          selectbackground="#007acc", font=("Courier", 10), bd=0)
        self.lista_funciones.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.lista_funciones.bind("<<ListboxSelect>>", self.analizar_seleccion)
        self.lista_funciones.insert(tk.END, "troyano_red_demo")

        frame_right = tk.Frame(frame_main, bg="#1a1a1a")
        frame_right.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)

        frame_search = tk.Frame(frame_right, bg="#1a1a1a")
        frame_search.pack(fill=tk.X, pady=(0, 5))

        lbl_buscar = tk.Label(frame_search, text="🔍 Buscar:", fg="white", bg="#1a1a1a", font=("Courier", 9, "bold"))
        lbl_buscar.pack(side=tk.LEFT)

        self.entry_buscar = tk.Entry(frame_search, bg="#262626", fg="white", insertbackground="white", font=("Courier", 10), bd=1, width=25)
        self.entry_buscar.pack(side=tk.LEFT, padx=5)
        self.entry_buscar.bind("<Return>", lambda e: self.buscar_texto())

        btn_buscar = tk.Button(frame_search, text="Buscar", command=self.buscar_texto, bg="#262626", fg="#00ff00", font=("Arial", 9), bd=1)
        btn_buscar.pack(side=tk.LEFT, padx=5)

        # BOTÓN MEJORADO PARA NEUTRALIZAR AMENAZAS EN CASCADA
        self.btn_patch = tk.Button(frame_search, text="⚡ Neutralizar Amenazas (System/Red)", command=self.parchear_codigo, 
                                   bg="#f38ba8", fg="#1e1e2e", font=("Arial", 9, "bold"), bd=1, state=tk.DISABLED)
        self.btn_patch.pack(side=tk.RIGHT, padx=5)

        self.lbl_coincidencias = tk.Label(frame_search, text="", fg="#fab387", bg="#1a1a1a", font=("Courier", 9))
        self.lbl_coincidencias.pack(side=tk.LEFT, padx=10)

        lbl_byte = tk.Label(frame_right, text="[ Desensamblado (Bytecode) ]", fg="#00ff00", bg="#1a1a1a", font=("Courier", 10, "bold"))
        lbl_byte.pack(anchor="w")
        self.txt_bytecode = tk.Text(frame_right, bg="#1a1a1a", fg="#00ff00", font=("Courier", 10), height=14, bd=1, relief=tk.SOLID)
        self.txt_bytecode.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.txt_bytecode.tag_config("resaltado", background="#b4b400", foreground="black")

        lbl_cod = tk.Label(frame_right, text="[ Código Fuente (Editor de Escritura Directa) ]", fg="#007acc", bg="#1a1a1a", font=("Courier", 10, "bold"))
        lbl_cod.pack(anchor="w")
        self.txt_codigo = tk.Text(frame_right, bg="#1a1a1a", fg="white", font=("Courier", 10), height=12, bd=1, relief=tk.SOLID)
        self.txt_codigo.pack(fill=tk.BOTH, expand=True)

    def buscar_texto(self):
        self.txt_bytecode.tag_remove("resaltado", "1.0", tk.END)
        palabra = self.entry_buscar.get().strip()
        if not palabra: return
        posicion, contador, primera = "1.0", 0, None
        while True:
            posicion = self.txt_bytecode.search(palabra, posicion, stopindex=tk.END, nocase=True)
            if not posicion: break
            if not primera: primera = posicion
            fin_posicion = f"{posicion}+{len(palabra)}c"
            self.txt_bytecode.tag_add("resaltado", posicion, fin_posicion)
            posicion = fin_posicion
            contador += 1
        if contador > 0:
            self.lbl_coincidencias.config(text=f" Encontrados: {contador}")
            self.txt_bytecode.see(primera)
        else:
            self.lbl_coincidencias.config(text=" Sin resultados")

    def analizar_seleccion(self, event):
        seleccion = self.lista_funciones.curselection()
        if not seleccion: return
        nombre_func = self.lista_funciones.get(seleccion)
        objeto_funcion = self.mapeo_functions.get(nombre_func)
        
        if objeto_funcion:
            import io, sys
            stdout_viejo = sys.stdout
            sys.stdout = buffer = io.StringIO()
            dis.dis(objeto_funcion)
            sys.stdout = stdout_viejo
            
            self.txt_bytecode.delete("1.0", tk.END)
            self.txt_bytecode.insert(tk.END, buffer.getvalue())
            
            try:
                fuente = inspect.getsource(objeto_funcion)
                self.txt_codigo.delete("1.0", tk.END)
                self.txt_codigo.insert(tk.END, fuente)
            except:
                self.txt_codigo.delete("1.0", tk.END)
                self.txt_codigo.insert(tk.END, "# Fuente directa no disponible en memoria.")

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Python", "*.py")], title="Auditar Script Peligroso")
        if not ruta: return
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
            arbol = ast.parse(contenido)
            self.lista_funciones.delete(0, tk.END)
            self.mapeo_functions.clear()
            
            for nodo in ast.walk(arbol):
                if isinstance(nodo, ast.FunctionDef):
                    nombre = nodo.name
                    self.lista_funciones.insert(tk.END, nombre)
                    codigo_compilado = compile(ast.Module(body=[nodo], type_ignores=[]), filename="<ast>", mode="exec")
                    entorno = {}
                    exec(codigo_compilado, globals(), entorno)
                    self.mapeo_functions[nombre] = entorno[nombre]
            
            self.ruta_archivo_actual = ruta
            self.btn_patch.config(state=tk.NORMAL) 
            self.txt_bytecode.delete("1.0", tk.END)
            self.txt_bytecode.insert("1.0", f"[+] ARCHIVO EN MEMORIA FORENSE:\n{ruta}\n\nSeleccione una función a la izquierda para auditar.")
            self.txt_codigo.delete("1.0", tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al abrir archivo: {e}")

    def parchear_codigo(self):
        """
        FUNCIÓN DE ESCRITURA INTEGRAL: Escanea el Árbol AST buscando llamadas
        peligrosas al sistema operativo (os.system) o de red (requests, urllib, socket)
        y las desarma reemplazándolas por un salto seguro.
        """
        if not self.ruta_archivo_actual:
            messagebox.showwarning("Aviso", "Debes abrir un archivo físico para sobreescribirlo.")
            return

        confirmar = messagebox.askyesno("Confirmación Forense", 
            "¿Deseas aplicar PARCHEO DE SEGURIDAD?\nEsto reescribirá y neutralizará las firmas del archivo.")
        
        if not confirmar: return

        try:
            with open(self.ruta_archivo_actual, "r", encoding="utf-8") as f:
                codigo_original = f.read()

            arbol = ast.parse(codigo_original)

            class TransformadorAntimalware(ast.NodeTransformer):
                def visit_Expr(self, nodo):
                    # Verificar si la expresión contiene una llamada a una función
                    if isinstance(nodo.value, ast.Call):
                        func = nodo.value.func
                        
                        # CASO 1: Llamadas estructuradas como módulo.función (ej. os.system, requests.get)
                        if isinstance(func, ast.Attribute):
                            # Obtener el nombre del módulo si está disponible
                            modulo_nombre = ""
                            if isinstance(func.value, ast.Name):
                                modulo_nombre = func.value.id
                            # O si es submódulo (ej. urllib.request)
                            elif isinstance(func.value, ast.Attribute):
                                modulo_nombre = func.value.attr

                            # Firmas Peligrosas de Sistema y Red
                            sub_funciones_alertas = ['system', 'get', 'post', 'urlopen', 'connect']
                            modulos_alertas = ['os', 'requests', 'request', 'urllib', 'socket']

                            if func.attr in sub_funciones_alertas or modulo_nombre in modulos_alertas:
                                print(f"[+] Amenaza identificada en AST ({modulo_nombre}.{func.attr}) -> Neutralizando...")
                                return ast.Pass() # Inyectar un NOP/pass seguro

                        # CASO 2: Llamadas directas (ej. si hicieron from os import system -> system())
                        elif isinstance(func, ast.Name):
                            funciones_directas_alertas = ['system', 'urlopen', 'connect']
                            if func.id in funciones_directas_alertas:
                                print(f"[+] Amenaza directa identificada en AST ({func.id}) -> Neutralizando...")
                                return ast.Pass()

                    return self.generic_visit(nodo)

            # Modificar la estructura lógica en frío
            arbol_modificado = TransformadorAntimalware().visit(arbol)
            ast.fix_missing_locations(arbol_modificado)

            import ast as ast_module
            codigo_parcheado = ast_module.unparse(arbol_modificado)

            # Escribir la desinfección al disco duro de forma permanente
            with open(self.ruta_archivo_actual, "w", encoding="utf-8") as f:
                f.write(codigo_parcheado)

            messagebox.showinfo("Éxito Forense", 
                "¡Análisis Completado!\n\nSe han desarmado las llamadas de Red y de Sistema localizadas en el script.")
            
            # Recargar ventana automáticamente para ver los cambios
            ruta = self.ruta_archivo_actual
            self.abrir_archivo()
            self.ruta_archivo_actual = ruta

        except Exception as e:
            messagebox.showerror("Error de Escritura", f"No se pudo completar el parcheo:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniGhidraApp(root)
    root.mainloop()
