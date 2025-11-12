Chatbot Financiero - Telegram

Chatbot en Python que permite a los usuarios interactuar con su cuenta bancaria desde Telegram.  

Funcionalidades principales

Autenticación con PIN
- Cada usuario se identifica con su ID de Telegram y un PIN por defecto (configurable).
- El sistema valida el PIN antes de permitir operaciones sensibles como movimientos o préstamos.

Consultas de saldo
- El usuario puede preguntar ¿Cuánto tengo en mi cuenta?" o "¿Cuál es mi saldo?".
- El bot responde con el saldo actual del usuario, calculado según sus movimientos.

Registro de movimientos
- Se pueden registrar ingresos o gastos usando lenguaje natural:
  - Ejemplo: “Pagué 2000 en supermercado”
  - Ejemplo: “Recibí 5000 de sueldo”
- El bot actualiza automáticamente el saldo y guarda el movimiento en el historial del usuario.

Consulta de movimientos
- El usuario podra pedi sus movimientos, "Mostrame los ultimos movimientos".
- El bot respondera con una lista de movimientos indicando con valor positivo o negativo si fue un gasto o un ingreso

Simulación de préstamos
- El usuario puede simular préstamos con diferentes montos y plazos:
  - Ejemplo: "Necesito un préstamo de 10000 en 12 cuotas"
- El bot calcula la cuota mensual, el total a pagar y la tasa según el perfil del usuario.
- Se almacena el préstamo simulado en su historial.

Consultar un prestamo
- El usuario podra consultar "¿Cuánto pagaría si pido 100.000 en 24 cuotas?"
- El bot le respondera la cuota mensual, el total a pagar y la tasa segun el perfil pero sin realizar el prestamo

Historial de préstamos
- Con el comando o mensaje “Ver mis préstamos”, el bot muestra todas las simulaciones de prestamos realizadas.

Consultas informativas
- El bot responde preguntas sobre temas financieros generales:
  - "¿Cuál es la tasa para préstamos personales?"
  - "¿Qué tarjetas ofrecen?"
  - "¿Conviene un plazo fijo?"

Contador de interacciones
- Lleva un registro del número total de interacciones que tuvo el usuario con el bot.
- Ejemplo: “¿Cuántas veces hablé con el bot?”



El archivo .env no se incluye en el repositorio por motivos de seguridad, ya que contiene información sensible como el token de acceso de Telegram.
En su lugar, se proporciona un archivo .env.template con todas las variables necesarias para ejecutar el proyecto.

Instrucciones

Duplicar el archivo de plantilla

Abrir el archivo .env con un editor de texto.

Agregar su token de Telegram obtenido desde @BotFather, reemplazando el valor correspondiente:

TELEGRAM_TOKEN=TU_TOKEN_AQUI

Guardar los cambios.
El bot utilizará automáticamente las variables definidas en el archivo .env al ejecutarse.


