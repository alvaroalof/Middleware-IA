import pytest
import json
from middleware import ContractManager


class TestContractManager:
    """
    Suite de pruebas para el ContractManager del Middleware de IA Operable Segura.
    """
    
    @pytest.fixture
    def manager(self):
        """Fixture que proporciona una instancia de ContractManager para las pruebas."""
        return ContractManager()
    
    @pytest.fixture
    def input_valido_crear_ticket(self):
        """Fixture con datos de entrada válidos para CREAR_TICKET."""
        return {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": 123,
                "prioridad": "ALTA",
                "descripcion": "Este es un ticket de alta prioridad que requiere atención inmediata"
            }
        }
    
    @pytest.fixture
    def input_valido_actualizar_estado(self):
        """Fixture con datos de entrada válidos para ACTUALIZAR_ESTADO."""
        return {
            "accion": "ACTUALIZAR_ESTADO",
            "parametros": {
                "id": 456,
                "prioridad": "MEDIA",
                "descripcion": "Actualización del estado del ticket con información relevante"
            }
        }
    
    @pytest.fixture
    def input_valido_eliminar_registro(self):
        """Fixture con datos de entrada válidos para ELIMINAR_REGISTRO."""
        return {
            "accion": "ELIMINAR_REGISTRO",
            "parametros": {
                "id": 789,
                "prioridad": "BAJA",
                "descripcion": "Eliminación del registro por duplicidad y obsolescencia del dato"
            }
        }
    
    def test_caso_exito_crear_ticket(self, manager, input_valido_crear_ticket):
        """Prueba caso exitoso: CREAR_TICKET con datos válidos."""
        resultado = manager.validate_input(input_valido_crear_ticket)
        
        # Verificar estructura básica de respuesta
        assert resultado["estado"] == "EXITOSO"
        assert "id_transaccion" in resultado
        assert len(resultado["id_transaccion"]) == 36  # UUID format
        
        # Verificar detalles del procesamiento
        assert "detalles" in resultado
        assert resultado["detalles"]["mensaje"] == "Operación completada exitosamente"
        assert "datos_adicionales" in resultado["detalles"]
        
        # Verificar datos específicos de la acción
        datos_adicionales = resultado["detalles"]["datos_adicionales"]
        assert datos_adicionales["accion_realizada"] == "CREAR_TICKET"
        assert datos_adicionales["ticket_id"] == 123
        assert datos_adicionales["prioridad_asignada"] == "ALTA"
        assert "descripcion_procesada" in datos_adicionales
        
        # Verificar que el resultado cumple con el esquema de salida
        assert manager.validate_output_format(resultado)
    
    def test_caso_exito_actualizar_estado(self, manager, input_valido_actualizar_estado):
        """Prueba caso exitoso: ACTUALIZAR_ESTADO con datos válidos."""
        resultado = manager.validate_input(input_valido_actualizar_estado)
        
        assert resultado["estado"] == "EXITOSO"
        assert resultado["detalles"]["datos_adicionales"]["accion_realizada"] == "ACTUALIZAR_ESTADO"
        assert resultado["detalles"]["datos_adicionales"]["registro_id"] == 456
        assert resultado["detalles"]["datos_adicionales"]["nueva_prioridad"] == "MEDIA"
        
        assert manager.validate_output_format(resultado)
    
    def test_caso_exito_eliminar_registro(self, manager, input_valido_eliminar_registro):
        """Prueba caso exitoso: ELIMINAR_REGISTRO con datos válidos."""
        resultado = manager.validate_input(input_valido_eliminar_registro)
        
        assert resultado["estado"] == "EXITOSO"
        assert resultado["detalles"]["datos_adicionales"]["accion_realizada"] == "ELIMINAR_REGISTRO"
        assert resultado["detalles"]["datos_adicionales"]["registro_eliminado"] == 789
        assert resultado["detalles"]["datos_adicionales"]["prioridad_original"] == "BAJA"
        
        assert manager.validate_output_format(resultado)
    
    def test_descripcion_corta(self, manager):
        """Prueba error: descripción con menos de 15 caracteres."""
        input_invalido = {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": 123,
                "prioridad": "ALTA",
                "descripcion": "Corto"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "error" in resultado["detalles"]
        error_str = str(resultado["detalles"]["error"])
        assert "descripcion" in error_str.lower()
        assert manager.validate_output_format(resultado)
    
    def test_accion_no_permitida(self, manager):
        """Prueba error: acción no permitida en el enum."""
        input_invalido = {
            "accion": "ACCION_INVALIDA",
            "parametros": {
                "id": 123,
                "prioridad": "ALTA",
                "descripcion": "Esta es una descripción válida con más de 15 caracteres"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "accion" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_prioridad_no_permitida(self, manager):
        """Prueba error: prioridad no permitida en el enum."""
        input_invalido = {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": 123,
                "prioridad": "URGENTE",
                "descripcion": "Esta es una descripción válida con más de 15 caracteres"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "prioridad" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_id_negativo(self, manager):
        """Prueba error: ID negativo (violación de minimum: 1)."""
        input_invalido = {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": -5,
                "prioridad": "ALTA",
                "descripcion": "Esta es una descripción válida con más de 15 caracteres"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "id" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_falta_campo_requerido(self, manager):
        """Prueba error: falta el campo requerido 'descripcion'."""
        input_invalido = {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": 123,
                "prioridad": "ALTA"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "descripcion" in resultado["detalles"]["error"]
        assert "required" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_tipo_dato_incorrecto(self, manager):
        """Prueba error: ID con tipo de dato incorrecto (string en lugar de integer)."""
        input_invalido = {
            "accion": "CREAR_TICKET",
            "parametros": {
                "id": "abc123",
                "prioridad": "ALTA",
                "descripcion": "Esta es una descripción válida con más de 15 caracteres"
            }
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "id" in resultado["detalles"]["error"]
        assert "integer" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_estructura_incompleta(self, manager):
        """Prueba error: estructura JSON incompleta (falta 'parametros')."""
        input_invalido = {
            "accion": "CREAR_TICKET"
        }
        
        resultado = manager.validate_input(input_invalido)
        
        assert resultado["estado"] == "ERROR_VALIDACION"
        assert "parametros" in resultado["detalles"]["error"]
        assert manager.validate_output_format(resultado)
    
    def test_uuid_transaccion_unico(self, manager, input_valido_crear_ticket):
        """Prueba que cada transacción genere un UUID único."""
        resultado1 = manager.validate_input(input_valido_crear_ticket)
        resultado2 = manager.validate_input(input_valido_crear_ticket)
        
        assert resultado1["id_transaccion"] != resultado2["id_transaccion"]
        assert len(resultado1["id_transaccion"]) == 36
        assert len(resultado2["id_transaccion"]) == 36
    
    def test_validacion_output_format(self, manager):
        """Prueba el método de validación de formato de salida."""
        # Respuesta válida
        respuesta_valida = {
            "estado": "EXITOSO",
            "id_transaccion": "550e8400-e29b-41d4-a716-446655440000",
            "detalles": {
                "mensaje": "Test",
                "datos_adicionales": {"test": "data"}
            }
        }
        
        assert manager.validate_output_format(respuesta_valida) == True
        
        # Respuesta inválida (falta estado)
        respuesta_invalida = {
            "id_transaccion": "550e8400-e29b-41d4-a716-446655440000",
            "detalles": {"mensaje": "Test"}
        }
        
        assert manager.validate_output_format(respuesta_invalida) == False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])