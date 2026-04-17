import json
import uuid
from typing import Dict, Any, Optional
from jsonschema import validate, ValidationError, Draft7Validator
from pydantic import BaseModel


class ContractManager:
    """
    Middleware de IA Operable Segura que valida contratos JSON
    para garantizar la integridad y seguridad de las operaciones.
    """
    
    def __init__(self, input_schema_path: str = "schemas/input_contract.json", 
                 output_schema_path: str = "schemas/output_contract.json"):
        """
        Inicializa el ContractManager cargando los esquemas de validación.
        
        Args:
            input_schema_path: Ruta al esquema JSON de entrada
            output_schema_path: Ruta al esquema JSON de salida
        """
        self.input_schema = self._load_schema(input_schema_path)
        self.output_schema = self._load_schema(output_schema_path)
        self.input_validator = Draft7Validator(self.input_schema)
        self.output_validator = Draft7Validator(self.output_schema)
    
    def _load_schema(self, schema_path: str) -> Dict[str, Any]:
        """
        Carga un esquema JSON desde archivo.
        
        Args:
            schema_path: Ruta al archivo del esquema
            
        Returns:
            Diccionario con el esquema cargado
            
        Raises:
            FileNotFoundError: Si no se encuentra el archivo
            json.JSONDecodeError: Si el archivo no es JSON válido
        """
        try:
            with open(schema_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"No se encontró el esquema en: {schema_path}")
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Error al decodificar JSON en {schema_path}: {e}")
    
    def validate_input(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida los datos de entrada contra el esquema definido.
        
        Args:
            input_data: Diccionario con los datos de entrada a validar
            
        Returns:
            Respuesta en formato del contrato de salida
        """
        transaction_id = str(uuid.uuid4())
        
        try:
            # Validar el input contra el esquema
            validate(instance=input_data, schema=self.input_schema)
            
            # Si la validación es exitosa, procesar la acción
            result = self._process_action(input_data)
            
            response = {
                "estado": "EXITOSO",
                "id_transaccion": transaction_id,
                "detalles": {
                    "mensaje": "Operación completada exitosamente",
                    "datos_adicionales": result
                }
            }
            
        except ValidationError as e:
            # Capturar errores de validación y retornar formato estándar
            error_path = " -> ".join(str(p) for p in e.absolute_path) if e.absolute_path else "raíz"
            error_message = f"Error de validación en '{error_path}': {e.message}"
            
            response = {
                "estado": "ERROR_VALIDACION",
                "id_transaccion": transaction_id,
                "detalles": {
                    "error": error_message,
                    "mensaje": "Los datos de entrada no cumplen con el contrato especificado"
                }
            }
            
        except Exception as e:
            # Capturar otros errores internos
            response = {
                "estado": "ERROR_INTERNO",
                "id_transaccion": transaction_id,
                "detalles": {
                    "error": f"Error interno: {str(e)}",
                    "mensaje": "Ocurrió un error inesperado durante el procesamiento"
                }
            }
        
        # Validar que la respuesta cumpla con el esquema de salida
        try:
            validate(instance=response, schema=self.output_schema)
        except ValidationError:
            # Si hay error en el formato de respuesta, crear una respuesta mínima válida
            response = {
                "estado": "ERROR_INTERNO",
                "id_transaccion": transaction_id,
                "detalles": {
                    "error": "Error crítico en el formato de respuesta",
                    "mensaje": "No se pudo generar una respuesta válida"
                }
            }
        
        return response
    
    def _process_action(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesa la acción especificada en los datos de entrada.
        
        Args:
            input_data: Datos de entrada validados
            
        Returns:
            Diccionario con resultados del procesamiento
        """
        accion = input_data["accion"]
        parametros = input_data["parametros"]
        
        if accion == "CREAR_TICKET":
            return {
                "accion_realizada": "CREAR_TICKET",
                "ticket_id": parametros["id"],
                "prioridad_asignada": parametros["prioridad"],
                "descripcion_procesada": parametros["descripcion"][:50] + "..." if len(parametros["descripcion"]) > 50 else parametros["descripcion"]
            }
        
        elif accion == "ACTUALIZAR_ESTADO":
            return {
                "accion_realizada": "ACTUALIZAR_ESTADO",
                "registro_id": parametros["id"],
                "nueva_prioridad": parametros["prioridad"],
                "notas_actualizacion": parametros["descripcion"]
            }
        
        elif accion == "ELIMINAR_REGISTRO":
            return {
                "accion_realizada": "ELIMINAR_REGISTRO",
                "registro_eliminado": parametros["id"],
                "motivo": parametros["descripcion"],
                "prioridad_original": parametros["prioridad"]
            }
        
        else:
            raise ValueError(f"Acción no reconocida: {accion}")
    
    def validate_output_format(self, output_data: Dict[str, Any]) -> bool:
        """
        Verifica si los datos de salida cumplen con el esquema.
        
        Args:
            output_data: Datos de salida a validar
            
        Returns:
            True si es válido, False en caso contrario
        """
        try:
            validate(instance=output_data, schema=self.output_schema)
            return True
        except ValidationError:
            return False


# Ejemplo de uso
if __name__ == "__main__":
    # Crear instancia del ContractManager
    manager = ContractManager()
    
    # Ejemplo de entrada válida
    input_valido = {
        "accion": "CREAR_TICKET",
        "parametros": {
            "id": 123,
            "prioridad": "ALTA",
            "descripcion": "Este es un ticket de alta prioridad que requiere atención inmediata"
        }
    }
    
    # Procesar entrada válida
    resultado = manager.validate_input(input_valido)
    print("Resultado válido:")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    
    # Ejemplo de entrada inválida (descripción muy corta)
    input_invalido = {
        "accion": "CREAR_TICKET",
        "parametros": {
            "id": 456,
            "prioridad": "MEDIA",
            "descripcion": "Corto"
        }
    }
    
    # Procesar entrada inválida
    resultado_invalido = manager.validate_input(input_invalido)
    print("\nResultado inválido:")
    print(json.dumps(resultado_invalido, indent=2, ensure_ascii=False))