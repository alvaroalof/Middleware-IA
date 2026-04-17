# Middleware de IA Operable Segura con Python

Este proyecto implementa un middleware de IA Operable Segura que utiliza contratos JSON para garantizar la validación y seguridad de las operaciones.

## 🎯 Objetivo

Proporcionar una capa de seguridad y validación robusta para operaciones de IA mediante el uso de contratos JSON definidos, asegurando que solo se procesen datos que cumplan con las especificaciones requeridas.

## 📋 Características

- ✅ **Validación de Contratos**: Esquemas JSON para entrada y salida
- ✅ **Seguridad**: Captura y manejo de errores de validación
- ✅ **Trazabilidad**: UUID único para cada transacción
- ✅ **Extensibilidad**: Fácil adición de nuevas acciones y validaciones
- ✅ **Testing**: Suite completa de pruebas con pytest
- ✅ **Documentación**: Código bien documentado y comentado
- 🖥️ **Interfaz Gráfica**: GUI intuitiva con Tkinter para fácil uso
- 📊 **Historial de Operaciones**: Registro completo con detalles y búsqueda
- ✨ **Validación en Tiempo Real**: Indicadores visuales de validación de campos

## 📁 Estructura del Proyecto

```
├── requirements.txt              # Dependencias del proyecto
├── middleware.py                 # Implementación principal del ContractManager
├── gui.py                        # Interfaz gráfica de usuario (Tkinter)
├── test_middleware.py           # Suite de pruebas completas
├── README.md                    # Este archivo
└── schemas/                     # Directorio de contratos JSON
    ├── input_contract.json      # Esquema de entrada
    └── output_contract.json     # Esquema de salida
```

## 🚀 Instalación

1. Clonar o descargar el proyecto
2. Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## 🖥️ Interfaz Gráfica (GUI)

El proyecto incluye una interfaz gráfica intuitiva desarrollada con Tkinter para facilitar el uso del Middleware.

### Ejecutar la GUI

```bash
python gui.py
```

### Características de la GUI

- 📝 **Formulario de Entrada**: Campos validados en tiempo real
- ✅ **Indicadores Visuales**: ✓/✗ para validación de campos
- 📊 **Resultados Formateados**: Visualización JSON con colores
- 📋 **Historial de Operaciones**: Registro completo con detalles
- 🎯 **Pruebas Rápidas**: Botones para casos de prueba predefinidos
- 🔍 **Detalles del Historial**: Ventana emergente con información completa

### Componentes de la Interfaz

1. **Panel Izquierdo - Datos de Entrada**
   - Selector de acción (CREAR_TICKET, ACTUALIZAR_ESTADO, ELIMINAR_REGISTRO)
   - Campo ID con validación numérica
   - Selector de prioridad (BAJA, MEDIA, ALTA)
   - Campo de descripción con contador de caracteres
   - Botones de prueba rápida

2. **Panel Derecho - Resultados**
   - Pestaña "Resultado Actual": Muestra la respuesta JSON formateada
   - Pestaña "Historial de Operaciones": Tabla con todas las transacciones
   - Botón para ver detalles de operaciones seleccionadas

3. **Validación en Tiempo Real**
   - Indicadores verdes (✓) para campos válidos
   - Indicadores rojos (✗) para campos inválidos
   - Contador de caracteres para la descripción

4. **Casos de Prueba Rápidos**
   - **Caso Válido**: Datos completamente válidos
   - **Descripción Corta**: Error de longitud mínima
   - **ID Inválido**: ID negativo o no numérico
   - **Acción Inválida**: Acción no permitida en el contrato

## 📖 Uso Básico

### Ejemplo de implementación:

```python
from middleware import ContractManager

# Crear instancia del gestor de contratos
manager = ContractManager()

# Datos de entrada válidos
input_data = {
    "accion": "CREAR_TICKET",
    "parametros": {
        "id": 123,
        "prioridad": "ALTA",
        "descripcion": "Este es un ticket de alta prioridad que requiere atención inmediata"
    }
}

# Procesar la solicitud
resultado = manager.validate_input(input_data)
print(resultado)
```

### Respuesta exitosa:
```json
{
  "estado": "EXITOSO",
  "id_transaccion": "550e8400-e29b-41d4-a716-446655440000",
  "detalles": {
    "mensaje": "Operación completada exitosamente",
    "datos_adicionales": {
      "accion_realizada": "CREAR_TICKET",
      "ticket_id": 123,
      "prioridad_asignada": "ALTA",
      "descripcion_procesada": "Este es un ticket de alta prioridad que requiere atención..."
    }
  }
}
```

### Respuesta con error de validación:
```json
{
  "estado": "ERROR_VALIDACION",
  "id_transaccion": "550e8400-e29b-41d4-a716-446655440001",
  "detalles": {
    "error": "Error de validación en 'parametros -> descripcion': 'Corto' is too short",
    "mensaje": "Los datos de entrada no cumplen con el contrato especificado"
  }
}
```

## 🔧 Contratos Disponibles

### Contrato de Entrada (`input_contract.json`)

- **accion**: Enum con valores permitidos
  - `CREAR_TICKET`
  - `ACTUALIZAR_ESTADO`
  - `ELIMINAR_REGISTRO`
- **parametros**:
  - `id`: Entero positivo (mínimo 1)
  - `prioridad`: Enum (`BAJA`, `MEDIA`, `ALTA`)
  - `descripcion`: String con mínimo 15 caracteres

### Contrato de Salida (`output_contract.json`)

- **estado**: Enum (`EXITOSO`, `ERROR_VALIDACION`, `ERROR_INTERNO`)
- **id_transaccion**: UUID único
- **detalles**: Objeto con información adicional

## 🧪 Ejecutar Pruebas

Para ejecutar la suite completa de pruebas:

```bash
pytest test_middleware.py -v
```

Para ejecutar pruebas específicas:

```bash
# Solo casos de éxito
pytest test_middleware.py::TestContractManager::test_caso_exito_crear_ticket -v

# Solo casos de error
pytest test_middleware.py::TestContractManager::test_descripcion_corta -v
```

## 📊 Casos de Prueba Cubiertos

### ✅ Casos de Éxito:
- CREAR_TICKET con datos válidos
- ACTUALIZAR_ESTADO con datos válidos
- ELIMINAR_REGISTRO con datos válidos

### ❌ Casos de Error:
- Descripción con menos de 15 caracteres
- Acción no permitida
- Prioridad no permitida
- ID negativo
- Campos requeridos faltantes
- Tipos de datos incorrectos
- Estructura JSON incompleta

### 🔍 Validaciones Adicionales:
- Unicidad de UUID de transacción
- Validación de formato de salida
- Manejo de errores internos

## 🛡️ Características de Seguridad

1. **Validación Estricta**: Todos los datos de entrada son validados contra esquemas JSON
2. **Aislamiento de Errores**: Los errores de validación no exponen detalles internos del sistema
3. **Trazabilidad**: Cada operación tiene un UUID único para auditoría
4. **Sanitización**: Respuestas siempre cumplen con el formato de salida definido
5. **Manejo de Excepciones**: Captura robusta de errores inesperados

## 🔮 Extensiones Posibles

- Agregar nuevas acciones al esquema de entrada
- Implementar autenticación y autorización
- Integrar con bases de datos para persistencia
- Agregar logging y monitoreo
- Implementar rate limiting
- Conectar con APIs externas

## 📝 Requisitos del Sistema

- Python 3.7+
- jsonschema 4.21.1+
- pytest 8.2.0+
- pydantic 2.7.1+

## 🤝 Contribución

1. Fork del proyecto
2. Crear feature branch
3. Implementar cambios con pruebas
4. Ejecutar suite de pruebas
5. Submit pull request

## 📄 Licencia

Este proyecto es para fines educativos y de demostración.

## 👨‍💻 Autor

Implementado como parte de prácticas de programación en IA Operable Segura.

---

**Nota**: Este middleware está diseñado para ser una capa de seguridad fundamental en sistemas de IA, garantizando que solo se procesen datos válidos y estructurados según los contratos definidos.