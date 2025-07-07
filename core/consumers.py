import json

from channels.generic.websocket import AsyncWebsocketConsumer


class BotonConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = "boton"
        # Únete al grupo
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        # Sal del grupo
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Este método se llama cuando el grupo recibe el evento 'boton.presionado'
    async def boton_presionado(self, event):
        restantes = event["restantes"]
        # Envía el mensaje a WebSocket en formato JSON
        await self.send(
            text_data=json.dumps(
                {
                    "message": "Botón presionado",
                    "restantes": restantes,
                }
            )
        )
