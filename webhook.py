import flask
from flask import Flask, request
import json
import requests
import os

# --- 1. Configuración de Variables de Entorno ---
# Estas variables son sensibles y deben cargarse desde un archivo .env o variables de entorno
VERIFY_TOKEN = os.environ.get('VERIFY_TOKEN', 'brandolipedacenteno123') # 🔑 Token que TÚ defines
ACCESS_TOKEN = os.environ.get('ACCESS_TOKEN', 'EAAqvbZAABtdwBPiZAV8Fmh5JvwDZC9oOHUJ9tgDXL9qlxOqvJ3ZBJlvhOGg3hvOBL5psOIM9TqZBcZBnXpfJSB0viDa9h4fxWrfo8dEzpHGyOVo7qRxbSyl5y4cVZAkBGGaSZA8vavDETZCzFrdmotOS2NXOHPWbZB4O3fjLduquAy9Bc6MAcSLLfMZClCDZC4Id9wZDZD') # ⚙️ Token de Acceso Permanente de Meta
PORT = int(os.environ.get('PORT', 5000))

app = Flask(__name__)

# --- 2. Endpoint de Verificación (GET) ---
# Facebook llama a este endpoint para verificar que la URL es legítima.
@app.route("/webhook", methods=["GET"])
def webhook_verification():
    """
    Verifica el token de seguridad cuando configuras el webhook en Meta.
    """
    # Tu código debe verificar el token enviado por Meta
    if request.args.get("hub.verify_token") == VERIFY_TOKEN:
        print("Webhook verificado exitosamente.")
        # Meta espera que respondas con el 'hub.challenge'
        return request.args.get("hub.challenge"), 200
    else:
        print("Fallo en la verificación del token.")
        return "Fallo en la verificación del token.", 403

# --- 3. Endpoint de Eventos (POST) ---
# Meta llama a este endpoint cuando ocurre un evento (ej. cliente responde, estado de entrega de factura).
@app.route("/webhook", methods=["POST"])
def webhook_event():
    """
    Maneja los datos entrantes del webhook de Meta (mensajes, estados, etc.).
    """
    try:
        data = request.get_json()
        
        # Opcional: Escribir el payload completo para depuración
        # with open('webhook_payload.json', 'w') as f:
        #     json.dump(data, f, indent=4)
        
        # Verificar que el evento es de WhatsApp y tiene datos relevantes
        if data.get("object") == "whatsapp_business_account":
            for entry in data.get("entry", []):
                for change in entry.get("changes", []):
                    # El 'value' contiene la información real de WhatsApp
                    value = change.get("value", {})
                    
                    if value.get("messaging_product") == "whatsapp":
                        # Aquí puedes diferenciar el tipo de evento:
                        
                        # A. Recepción de Mensaje del Cliente
                        if value.get("messages"):
                            for message in value["messages"]:
                                phone_number = message["from"]
                                text = message["text"]["body"] if "text" in message else "[Tipo de mensaje no texto]"
                                print(f"👉 Mensaje de {phone_number}: {text}")
                                
                                # Lógica para procesar la respuesta del cliente (opcional)
                                # Por ejemplo, si el cliente responde "Gracias" a la factura.

                        # B. Notificación de Estado de Mensaje (Entrega/Lectura)
                        elif value.get("statuses"):
                            for status in value["statuses"]:
                                message_id = status["id"]
                                delivery_status = status["status"]
                                recipient_number = status["recipient_id"]
                                
                                print(f"🔔 Estado del Mensaje ID {message_id} para {recipient_number}: {delivery_status}")
                                
                                # Lógica crucial para las facturas:
                                # Actualiza tu base de datos con el estado de la factura enviada (entregada/leída).
                                if delivery_status == "delivered":
                                    print(f"✅ Factura entregada al cliente {recipient_number}.")
                                elif delivery_status == "read":
                                    print(f"👀 Factura leída por el cliente {recipient_number}.")
                                
                        # C. Otros Tipos de Eventos (Ej. errores, plantillas, etc.)
                        else:
                            print("Otro evento de WhatsApp recibido.")

        return "Evento recibido.", 200

    except Exception as e:
        print(f"Error procesando el webhook: {e}")
        return "Error interno del servidor.", 500

# --- 4. Ejecución del Servidor Flask ---
if __name__ == "__main__":
    # Importante: Usa 'host="0.0.0.0"' para que sea accesible externamente
    # En producción, usa un servidor Gunicorn/Waitress para estabilidad
    app.run(host="0.0.0.0", port=PORT)