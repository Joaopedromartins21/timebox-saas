import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from src.models.conversation import db, Intent
from src.routes.chatbot import chatbot_bp

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app)

app.register_blueprint(chatbot_bp, url_prefix='/api/v1')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def init_default_intents():
    """Initialize default intents for the chatbot"""
    default_intents = [
        {
            'name': 'greeting',
            'description': 'User greetings',
            'patterns': ['oi', 'olá', 'boa tarde', 'bom dia', 'boa noite', 'hey', 'hello'],
            'responses': ['Olá! Como posso ajudá-lo hoje?', 'Oi! Em que posso ser útil?'],
            'action': None
        },
        {
            'name': 'schedule_appointment',
            'description': 'Schedule an appointment',
            'patterns': ['agendar', 'marcar', 'quero marcar', 'preciso agendar', 'consulta', 'horário'],
            'responses': ['Vou ajudá-lo a agendar. Que tipo de serviço você precisa?'],
            'action': 'schedule_appointment'
        },
        {
            'name': 'cancel_appointment',
            'description': 'Cancel an appointment',
            'patterns': ['cancelar', 'desmarcar', 'não posso mais', 'cancelamento'],
            'responses': ['Vou ajudá-lo a cancelar o agendamento. Preciso de algumas informações.'],
            'action': 'cancel_appointment'
        },
        {
            'name': 'check_availability',
            'description': 'Check available time slots',
            'patterns': ['disponível', 'horários', 'vagas', 'livre', 'que horas', 'quando'],
            'responses': ['Vou verificar a disponibilidade para você.'],
            'action': 'check_availability'
        },
        {
            'name': 'get_info',
            'description': 'Get information about services',
            'patterns': ['informação', 'info', 'sobre', 'preço', 'valor', 'quanto custa', 'serviços'],
            'responses': ['Posso fornecer informações sobre nossos serviços.'],
            'action': 'get_info'
        },
        {
            'name': 'goodbye',
            'description': 'User farewell',
            'patterns': ['tchau', 'até logo', 'obrigado', 'valeu', 'bye', 'até mais'],
            'responses': ['Obrigado por usar o TimeBox! Tenha um ótimo dia!'],
            'action': None
        }
    ]
    
    for intent_data in default_intents:
        if not Intent.query.filter_by(name=intent_data['name']).first():
            intent = Intent(
                name=intent_data['name'],
                description=intent_data['description'],
                action=intent_data['action']
            )
            intent.set_patterns(intent_data['patterns'])
            intent.set_responses(intent_data['responses'])
            db.session.add(intent)
    
    db.session.commit()

with app.app_context():
    db.create_all()
    init_default_intents()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5004, debug=True)
