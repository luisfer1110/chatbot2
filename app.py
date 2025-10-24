from flask import Flask, request, jsonify, render_template
import pusher
from flask_cors import CORS

from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Configuración del cliente de Pusher (usar solo en el servidor)
pusher_client = pusher.Pusher(
    app_id=os.getenv('PUSHER_APP_ID', '2065428'),
    key=os.getenv('PUSHER_KEY', '1e124308c847f6b4c4ab'),
    secret=os.getenv('PUSHER_SECRET', '594a5d46d5c4a59e7da2'),
    cluster=os.getenv('PUSHER_CLUSTER', 'us2'),
    ssl=True
)


def generate_bot_reply(message: str) -> str:
    m = (message or '').strip().lower()

    def has_any(*keywords):
        return any(k in m for k in keywords)

    # Saludo y bienvenida
    if has_any('hola','buenos días','buenas','hello','hi'):
        return '¡Hola! 👋 Soy el asistente de Industria SP. Nos especializamos en maquinaria de alta gama para la industria alimentaria: hornos, sistemas de cocción y líneas de proceso integradas. ¿En qué podemos ayudarte?'

    # Ayuda general
    if has_any('ayuda','help'):
        return ('Con gusto. En Industria SP diseñamos y fabricamos soluciones alimentarias con enfoque sanitario y calidad premium.\n'
                'Puedes preguntar por productos (hornos industriales, cocinas/marmitas, mezcladoras, transporte y dosificación grado alimentario, pasteurización y CIP/SIP),\n'
                'por servicios (ingeniería, instalación, puesta en marcha, mantenimiento, refacciones y capacitación),\n'
                'o por calidad, materiales y normativas del sector (HACCP, EHEDG, NSF, FDA/USDA, GMP/BPM).\n'
                '¿Qué necesitas?')

    # Enfoque sector alimentario y normativas
    if has_any('alimentaria','alimentos','food','higiene','sanitario','sanitaria','haccp','ehdg','nsf','usda','fda','gmp','bpm'):
        return ('Diseño higiénico para alimentos: superficies sanitarias, drenajes y sellos grado alimentario; limpieza eficiente (CIP/SIP).\n'
                'Materiales: acero inoxidable AISI 304/316L, opciones de electropulido y pasivado; rugosidades orientadas a higiene.\n'
                'Conformidad con HACCP y buenas prácticas; integración con registros y trazabilidad del proceso.\n'
                'Cuéntame tu producto (panificación, cárnicos, lácteos, snacks, bebidas, salsas) y necesidades de proceso.')

    # Hornos
    if has_any('horno','hornos','túnel','tunel','convección','conveccion','rotativo'):
        return ('Hornos industriales de Industria SP:\n'
                '- Túnel y convección para panificación y snacks\n'
                '- Opciones de energía: gas, eléctrica o vapor\n'
                '- Control térmico y flujo de aire; banda y dimensiones personalizadas\n'
                '- Diseño higiénico y limpieza ágil\n'
                'Para cotizar: producto, capacidad (kg/h o bandejas/h), temperatura, dimensiones y fuente de energía preferida.')

    # Cocinas / marmitas / cocción
    if has_any('cocina','cocinas','marmita','cocción','coccion','caldera','olla industrial'):
        return ('Equipos de cocción alimentaria:\n'
                '- Marmitas y cocinas industriales (vapor/eléctricas)\n'
                '- Agitación, control de temperatura y dosificación\n'
                '- Superficies sanitarias, válvulas y sellos grado alimentario\n'
                'Indica receta/proceso, volumen, temperatura, viscosidad y requisitos de limpieza para recomendar el equipo.')

    # Transporte y dosificación grado alimentario
    if has_any('transportador','transportadores','cinta','banda','dosificación','dosificacion','pesado','llenado','llenadora'):
        return ('Manejo y dosificación alimentaria:\n'
                '- Transportadores sanitarios (bandas, tornillos, elevadores)\n'
                '- Dosificación/llenado por peso o volumen\n'
                '- Integración con hornos, mezcladoras y empaque\n'
                'Comparte caudales, dimensiones, producto y nivel de automatización deseado.')

    # Pasteurización / esterilización
    if has_any('pasteur','esteril','blanqueado','blanching'):
        return ('Sistemas de pasteurización/esterilización:\n'
                '- Túneles, marmitas o soluciones continuas según aplicación\n'
                '- Control térmico y registro; cumplimiento sanitario\n'
                'Indica producto, temperatura/tiempo objetivo y formato de empaque.')

    # CIP / limpieza
    if has_any('cip','sip','limpieza','lavado','washdown'):
        return ('CIP/SIP y diseño higiénico:\n'
                '- Circuitos de limpieza en sitio con recetas personalizadas\n'
                '- Materiales y acabados aptos para saneamiento\n'
                '¿Qué equipos integrarás al CIP y qué requerimientos de limpieza tienes?')

    # Calidad y control (QA)
    if has_any('calidad','qa','aseguramiento','iso','validación','validacion','fat','sat','control de calidad'):
        return ('Calidad en Industria SP:\n'
                '- Gestión de calidad y pruebas FAT/SAT antes de entrega\n'
                '- Protocolos de verificación y documentación técnica\n'
                '- Trazabilidad de materiales y registros de proceso\n'
                '¿Qué requisitos de calidad necesitas cumplir en tu planta?')

    # Certificaciones y normativas
    if has_any('certificación','certificaciones','normativa','normativas','regulación','regulacion','haccp','ehdg','nsf','fda','usda','gmp','bpm'):
        return ('Cumplimiento normativo en equipos alimentarios:\n'
                '- Diseño alineado a HACCP y principios EHEDG\n'
                '- Selección de componentes con conformidad NSF y prácticas FDA/USDA\n'
                '- Documentación de higiene, limpieza y mantenimiento\n'
                'Comparte las normativas que debes cumplir para ajustar el diseño.')

    # Materiales
    if has_any('material','materiales','inoxidable','acero','316','316l','304','ptfe','epdm','grado alimentario'):
        return ('Materiales y acabados:\n'
                '- Acero inoxidable AISI 304/316L en contacto con producto\n'
                '- Juntas/ sellos grado alimentario (PTFE, EPDM)\n'
                '- Pasivado y opción de electropulido para superficies sanitarias\n'
                '¿Qué material prefieres y qué condiciones de proceso manejas?')

    # Proceso de fabricación
    if has_any('fabricación','fabricacion','proceso de fabricación','soldadura','pulido','pasivado','electropulido','acabado','sanitizado'):
        return ('Proceso de fabricación de alta gama:\n'
                '- Soldadura TIG/MIG con tratamiento de cordones para higiene\n'
                '- Pulido y pasivado; superficies lisas orientadas a limpieza\n'
                '- Ensamble, pruebas funcionales y control QA\n'
                '¿Requieres especificaciones de acabado o procedimientos particulares (PQR/WPS)?')

    # Automatización
    if has_any('automatización','automatizacion','plc','hmi','scada','instrumentación','instrumentacion','sensores','registro','trazabilidad'):
        return ('Automatización y control:\n'
                '- Integración PLC/HMI y registro de variables\n'
                '- Sensores, instrumentación y trazabilidad del proceso\n'
                '- Integración con sistemas SCADA/mes si lo requieres\n'
                '¿Qué nivel de automatización y registro necesitas?')

    # Documentación técnica
    if has_any('documentación','documentacion','manual','manuales','procedimientos','sop','pqr','wps','certificados','certificado','especificaciones','datasheet','hoja de datos'):
        return ('Documentación técnica entregable:\n'
                '- Manuales de operación y mantenimiento\n'
                '- SOPs de limpieza y recetas CIP/SIP\n'
                '- Protocolos y reportes FAT/SAT\n'
                '- Certificados de materiales y componentes (MTC), trazabilidad\n'
                '- Procedimientos de soldadura (PQR/WPS) cuando aplica\n'
                '- Datasheets y listas de repuestos\n'
                '¿Qué documentación necesitas para tu auditoría o validación?')
 
    # Servicios
    if has_any('servicio','servicios','instalación','instalacion','mantenimiento','soporte','postventa','refacciones','repuestos','capacitación','capacitacion'):
        return ('Servicios de Industria SP:\n'
                '- Ingeniería, fabricación y montaje\n'
                '- Instalación y puesta en marcha\n'
                '- Mantenimiento preventivo y correctivo\n'
                '- Refacciones originales y soporte técnico\n'
                '- Capacitación operativa\n'
                '¿En qué servicio te apoyamos y para qué equipo/planta?')

    # Productos (listado general)
    if has_any('producto','productos','equipo','equipos','catálogo','catalogo'):
        return ('Portafolio de Industria SP (alimentaria):\n'
                '- Hornos industriales (túnel, convección, rotativos)\n'
                '- Cocinas/marmitas y sistemas de cocción\n'
                '- Mezcladoras y sistemas de proceso\n'
                '- Transporte y dosificación grado alimentario\n'
                '- Pasteurización/esterilización\n'
                '- CIP/SIP e integración de líneas\n'
                '¿Sobre cuál te gustaría más información?')

    # Cotización
    if has_any('cotización','cotizacion','precio','presupuesto','quote'):
        return ('Con gusto cotizamos. Para avanzar, compártenos:\n'
                '- Equipo (horno, cocina/marmita, mezcladora, transporte/dosificación, CIP, etc.)\n'
                '- Producto y proceso (temperatura, tiempo, viscosidad)\n'
                '- Capacidad/caudal y dimensiones\n'
                '- Fuente de energía (gas, eléctrica, vapor)\n'
                '- Materiales (AISI 304/316L), requisitos sanitarios y normativas (HACCP/EHEDG/NSF/FDA)\n'
                '- Ubicación y plazo estimado\n'
                'Con esos datos nuestro equipo te contactará.')

    # Sector
    if has_any('sector','industria','ramo','aplicación','aplicacion'):
        return ('Nos enfocamos en la industria alimentaria y adaptamos la solución a tu proceso.\n'
                'Cuéntame tu sector (panificación, cárnicos, lácteos, bebidas, snacks, salsas, etc.) y requerimientos.')

    # Hora
    if has_any('horario','hora','tiempo'):
        return f'La hora actual es {datetime.now().strftime("%H:%M:%S")}. Si deseas agendar una asesoría técnica, tomaré tus datos y coordinamos.'

    # Agradecimiento
    if has_any('gracias','thank'):
        return '¡Con gusto! Para equipos alimentarios de Industria SP, estoy aquí para ayudarte. 😊'

    # Contacto
    if has_any('contacto','contactar','correo','telefono','teléfono'):
        return ('Con gusto te enlazo con nuestro equipo comercial/técnico.\n'
                'Por favor, comparte nombre, correo, teléfono y el equipo/servicio de interés para seguimiento.')

    # Plazos
    if has_any('entrega','plazo','lead time','tiempo de entrega'):
        return ('Los plazos dependen del alcance y especificaciones (equipo, materiales, proceso).\n'
                'Si compartes detalles, te damos una fecha estimada.')

    # Respuesta por defecto
    return ('Entendido. En Industria SP fabricamos maquinaria de alta gama para alimentos (hornos, cocinas y líneas de proceso), con enfoque en calidad y normativas.\n'
            '¿Puedes compartir más detalles (producto, proceso, capacidad, energía, requisitos sanitarios/normativos)?\n'
            'Así te orientamos mejor.')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/message', methods=['POST'])
def message():
    try:
        data = request.get_json(force=True)
        text = (data.get('message') or '').strip()
        user = (data.get('user') or 'usuario').strip() or 'usuario'

        if not text:
            return jsonify({'ok': False, 'error': 'Mensaje vacío'}), 400

        # Publicamos el mensaje del usuario
        pusher_client.trigger('chat', 'message', {
            'sender': user,
            'text': text
        })

        # Generamos y publicamos la respuesta del bot
        reply = generate_bot_reply(text)
        pusher_client.trigger('chat', 'message', {
            'sender': 'bot',
            'text': reply
        })

        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', '5000'))
    debug = os.getenv('DEBUG', 'true').lower() == 'true'
    from mi_chatbot import create_app
    from mi_chatbot.config import load_config

    config = load_config()
    app = create_app(config)

    # Parámetros de ejecución (conserva HOST/PORT/DEBUG desde entorno)
    port = int(os.getenv('PORT', '5000'))
    debug = os.getenv('DEBUG', 'False').lower() in ('1', 'true', 'yes', 'y')

    app.run(host=os.getenv('HOST', '0.0.0.0'), port=port, debug=debug)