import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
from datetime import datetime
from middleware import ContractManager


class MiddlewareGUI:
    """
    Interfaz Gráfica para el Middleware de IA Operable Segura.
    Proporciona una interfaz intuitiva para interactuar con el ContractManager.
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Middleware de IA Operable Segura")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Inicializar el ContractManager
        try:
            self.manager = ContractManager()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo inicializar el ContractManager: {e}")
            root.destroy()
            return
        
        # Historial de operaciones
        self.operation_history = []
        
        # Variables para los campos del formulario
        self.accion_var = tk.StringVar()
        self.id_var = tk.StringVar()
        self.prioridad_var = tk.StringVar()
        self.descripcion_var = tk.StringVar()
        
        # Variables para validación visual
        self.id_valid = tk.BooleanVar(value=False)
        self.descripcion_valid = tk.BooleanVar(value=False)
        
        self.setup_ui()
        self.setup_validation()
    
    def setup_ui(self):
        """Configura la interfaz de usuario principal."""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar pesos para que la interfaz sea redimensionable
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="Middleware de IA Operable Segura", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Panel izquierdo - Formulario de entrada
        self.setup_input_panel(main_frame)
        
        # Panel derecho - Resultados y historial
        self.setup_output_panel(main_frame)
        
        # Barra de estado
        self.setup_status_bar(main_frame)
    
    def setup_input_panel(self, parent):
        """Configura el panel de entrada de datos."""
        input_frame = ttk.LabelFrame(parent, text="Datos de Entrada", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        
        # Campo: Acción
        ttk.Label(input_frame, text="Acción:").grid(row=0, column=0, sticky=tk.W, pady=5)
        accion_combo = ttk.Combobox(input_frame, textvariable=self.accion_var, 
                                   values=["CREAR_TICKET", "ACTUALIZAR_ESTADO", "ELIMINAR_REGISTRO"],
                                   state="readonly", width=25)
        accion_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        accion_combo.current(0)
        
        # Campo: ID
        ttk.Label(input_frame, text="ID:").grid(row=1, column=0, sticky=tk.W, pady=5)
        id_frame = ttk.Frame(input_frame)
        id_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        id_frame.columnconfigure(0, weight=1)
        
        id_entry = ttk.Entry(id_frame, textvariable=self.id_var, width=20)
        id_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        self.id_status_label = ttk.Label(id_frame, text="✓", foreground="green")
        self.id_status_label.grid(row=0, column=1, padx=(5, 0))
        self.id_status_label.grid_remove()
        
        # Campo: Prioridad
        ttk.Label(input_frame, text="Prioridad:").grid(row=2, column=0, sticky=tk.W, pady=5)
        prioridad_combo = ttk.Combobox(input_frame, textvariable=self.prioridad_var,
                                      values=["BAJA", "MEDIA", "ALTA"],
                                      state="readonly", width=25)
        prioridad_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        prioridad_combo.current(1)
        
        # Campo: Descripción
        ttk.Label(input_frame, text="Descripción:").grid(row=3, column=0, sticky=(tk.W, tk.N), pady=5)
        desc_frame = ttk.Frame(input_frame)
        desc_frame.grid(row=3, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        desc_frame.columnconfigure(0, weight=1)
        desc_frame.rowconfigure(0, weight=1)
        
        self.desc_text = scrolledtext.ScrolledText(desc_frame, width=30, height=5, wrap=tk.WORD)
        self.desc_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.desc_status_label = ttk.Label(desc_frame, text="✓", foreground="green")
        self.desc_status_label.grid(row=0, column=1, padx=(5, 0), sticky=tk.N)
        self.desc_status_label.grid_remove()
        
        # Contador de caracteres
        self.char_count_label = ttk.Label(input_frame, text="Caracteres: 0/15 mínimo", 
                                        font=('Arial', 9))
        self.char_count_label.grid(row=4, column=1, sticky=tk.W)
        
        # Botones de acción
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Procesar Solicitud", 
                  command=self.process_request).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Limpiar Formulario", 
                  command=self.clear_form).grid(row=0, column=1, padx=5)
        
        # Botones de prueba rápida
        test_frame = ttk.LabelFrame(input_frame, text="Pruebas Rápidas", padding="5")
        test_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(test_frame, text="Caso Válido", 
                  command=self.load_valid_case).grid(row=0, column=0, padx=5, pady=2)
        ttk.Button(test_frame, text="Descripción Corta", 
                  command=self.load_short_desc_case).grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(test_frame, text="ID Inválido", 
                  command=self.load_invalid_id_case).grid(row=1, column=0, padx=5, pady=2)
        ttk.Button(test_frame, text="Acción Inválida", 
                  command=self.load_invalid_action_case).grid(row=1, column=1, padx=5, pady=2)
    
    def setup_output_panel(self, parent):
        """Configura el panel de salida y resultados."""
        output_frame = ttk.LabelFrame(parent, text="Resultados", padding="10")
        output_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        output_frame.rowconfigure(1, weight=1)
        
        # Notebook con pestañas
        notebook = ttk.Notebook(output_frame)
        notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Pestaña de resultado actual
        result_frame = ttk.Frame(notebook)
        notebook.add(result_frame, text="Resultado Actual")
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, width=50, height=15, 
                                                    wrap=tk.WORD, font=('Courier', 9))
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Pestaña de historial
        history_frame = ttk.Frame(notebook)
        notebook.add(history_frame, text="Historial de Operaciones")
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # Treeview para el historial
        columns = ('Timestamp', 'Acción', 'Estado', 'ID Transacción')
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=120)
        
        self.history_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar para el historial
        history_scroll = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, 
                                      command=self.history_tree.yview)
        history_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.history_tree.configure(yscrollcommand=history_scroll.set)
        
        # Botón para ver detalles del historial
        ttk.Button(output_frame, text="Ver Detalles Seleccionados", 
                  command=self.view_history_details).grid(row=1, column=0, pady=10)
    
    def setup_status_bar(self, parent):
        """Configura la barra de estado."""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        status_frame.columnconfigure(1, weight=1)
        
        self.status_label = ttk.Label(status_frame, text="Listo para procesar solicitudes", 
                                     relief=tk.SUNKEN)
        self.status_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Contador de operaciones
        self.operation_count_label = ttk.Label(status_frame, text="Operaciones: 0")
        self.operation_count_label.grid(row=0, column=1, sticky=tk.E)
    
    def setup_validation(self):
        """Configura la validación en tiempo real de los campos."""
        # Validación del campo ID
        def validate_id(*args):
            try:
                value = self.id_var.get()
                if value and value.isdigit() and int(value) > 0:
                    self.id_valid.set(True)
                    self.id_status_label.grid()
                    self.id_status_label.configure(text="✓", foreground="green")
                else:
                    self.id_valid.set(False)
                    self.id_status_label.grid()
                    self.id_status_label.configure(text="✗", foreground="red")
            except:
                self.id_valid.set(False)
                self.id_status_label.grid_remove()
        
        self.id_var.trace('w', validate_id)
        
        # Validación del campo descripción
        def validate_descripcion(*args):
            content = self.desc_text.get(1.0, tk.END).strip()
            char_count = len(content)
            
            self.char_count_label.configure(text=f"Caracteres: {char_count}/15 mínimo")
            
            if char_count >= 15:
                self.descripcion_valid.set(True)
                self.desc_status_label.grid()
                self.desc_status_label.configure(text="✓", foreground="green")
            else:
                self.descripcion_valid.set(False)
                self.desc_status_label.grid()
                self.desc_status_label.configure(text="✗", foreground="red")
        
        self.desc_text.bind('<KeyRelease>', lambda e: validate_descripcion())
        self.desc_text.bind('<FocusOut>', lambda e: validate_descripcion())
    
    def get_form_data(self):
        """Obtiene los datos del formulario y los estructura según el contrato."""
        return {
            "accion": self.accion_var.get(),
            "parametros": {
                "id": int(self.id_var.get()) if self.id_var.get().isdigit() else 0,
                "prioridad": self.prioridad_var.get(),
                "descripcion": self.desc_text.get(1.0, tk.END).strip()
            }
        }
    
    def process_request(self):
        """Procesa la solicitud actual usando el ContractManager."""
        try:
            # Obtener datos del formulario
            input_data = self.get_form_data()
            
            # Actualizar estado
            self.status_label.configure(text="Procesando solicitud...")
            self.root.update()
            
            # Procesar con el ContractManager
            resultado = self.manager.validate_input(input_data)
            
            # Mostrar resultado
            self.display_result(resultado)
            
            # Agregar al historial
            self.add_to_history(input_data, resultado)
            
            # Actualizar estado
            estado = resultado["estado"]
            if estado == "EXITOSO":
                self.status_label.configure(text="✅ Operación completada exitosamente")
            elif estado == "ERROR_VALIDACION":
                self.status_label.configure(text="⚠️ Error de validación en los datos de entrada")
            else:
                self.status_label.configure(text="❌ Error interno del sistema")
            
        except Exception as e:
            error_msg = f"Error al procesar la solicitud: {str(e)}"
            messagebox.showerror("Error", error_msg)
            self.status_label.configure(text="❌ Error en el procesamiento")
    
    def display_result(self, result):
        """Muestra el resultado en el área de texto con formato JSON."""
        self.result_text.delete(1.0, tk.END)
        
        # Formatear JSON con colores según el estado
        formatted_json = json.dumps(result, indent=2, ensure_ascii=False)
        
        # Insertar el texto
        self.result_text.insert(tk.END, formatted_json)
        
        # Aplicar colores según el estado
        estado = result.get("estado", "")
        if estado == "EXITOSO":
            self.result_text.tag_add("success", "1.0", "2.0")
            self.result_text.tag_config("success", foreground="green")
        elif estado == "ERROR_VALIDACION":
            self.result_text.tag_add("error", "1.0", "2.0")
            self.result_text.tag_config("error", foreground="orange")
        elif estado == "ERROR_INTERNO":
            self.result_text.tag_add("critical", "1.0", "2.0")
            self.result_text.tag_config("critical", foreground="red")
    
    def add_to_history(self, input_data, result):
        """Agrega una operación al historial."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        accion = input_data.get("accion", "N/A")
        estado = result.get("estado", "N/A")
        id_transaccion = result.get("id_transaccion", "N/A")[:8] + "..."
        
        # Agregar al treeview
        self.history_tree.insert('', 0, values=(timestamp, accion, estado, id_transaccion))
        
        # Guardar en historial completo
        self.operation_history.append({
            'timestamp': timestamp,
            'input': input_data,
            'output': result
        })
        
        # Actualizar contador
        self.operation_count_label.configure(text=f"Operaciones: {len(self.operation_history)}")
    
    def view_history_details(self):
        """Muestra los detalles de la operación seleccionada en el historial."""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Por favor seleccione una operación del historial")
            return
        
        # Obtener el índice de la selección
        item = self.history_tree.item(selection[0])
        index = self.history_tree.get_children().index(selection[0])
        
        if index < len(self.operation_history):
            operation = self.operation_history[index]
            
            # Crear ventana de detalles
            detail_window = tk.Toplevel(self.root)
            detail_window.title(f"Detalles de Operación - {operation['timestamp']}")
            detail_window.geometry("800x600")
            
            notebook = ttk.Notebook(detail_window)
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Pestaña de entrada
            input_frame = ttk.Frame(notebook)
            notebook.add(input_frame, text="Datos de Entrada")
            
            input_text = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, font=('Courier', 9))
            input_text.pack(fill=tk.BOTH, expand=True)
            input_text.insert(tk.END, json.dumps(operation['input'], indent=2, ensure_ascii=False))
            
            # Pestaña de salida
            output_frame = ttk.Frame(notebook)
            notebook.add(output_frame, text="Resultado")
            
            output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, font=('Courier', 9))
            output_text.pack(fill=tk.BOTH, expand=True)
            output_text.insert(tk.END, json.dumps(operation['output'], indent=2, ensure_ascii=False))
    
    def clear_form(self):
        """Limpia todos los campos del formulario."""
        self.id_var.set("")
        self.descripcion_var.set("")
        self.desc_text.delete(1.0, tk.END)
        self.accion_var.set("CREAR_TICKET")
        self.prioridad_var.set("MEDIA")
        
        # Limpiar indicadores de validación
        self.id_status_label.grid_remove()
        self.desc_status_label.grid_remove()
        self.char_count_label.configure(text="Caracteres: 0/15 mínimo")
        
        self.status_label.configure(text="Formulario limpio - Listo para nueva solicitud")
    
    def load_valid_case(self):
        """Carga un caso de prueba válido."""
        self.accion_var.set("CREAR_TICKET")
        self.id_var.set("123")
        self.prioridad_var.set("ALTA")
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, "Este es un ticket de alta prioridad que requiere atención inmediata")
        self.status_label.configure(text="Caso de prueba válido cargado")
    
    def load_short_desc_case(self):
        """Carga un caso con descripción corta (inválido)."""
        self.accion_var.set("CREAR_TICKET")
        self.id_var.set("456")
        self.prioridad_var.set("MEDIA")
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, "Corto")
        self.status_label.configure(text="Caso con descripción corta cargado (inválido)")
    
    def load_invalid_id_case(self):
        """Carga un caso con ID inválido."""
        self.accion_var.set("CREAR_TICKET")
        self.id_var.set("-5")
        self.prioridad_var.set("ALTA")
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, "Este es un ticket con ID negativo para probar la validación")
        self.status_label.configure(text="Caso con ID inválido cargado")
    
    def load_invalid_action_case(self):
        """Carga un caso con acción inválida."""
        self.accion_var.set("ACCION_INVALIDA")
        self.id_var.set("789")
        self.prioridad_var.set("BAJA")
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, "Este es un caso con acción no permitida en el contrato")
        self.status_label.configure(text="Caso con acción inválida cargado")


def main():
    """Función principal para ejecutar la GUI."""
    root = tk.Tk()
    app = MiddlewareGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()