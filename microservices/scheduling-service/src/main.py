import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.schedule import db, ServiceType, BusinessHours
from src.routes.schedule import schedule_bp
from datetime import time

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app)

app.register_blueprint(schedule_bp, url_prefix='/api/v1')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def init_default_data():
    """Initialize default service types and business hours"""
    # Create default service types
    default_services = [
        {'name': 'Corte de Cabelo', 'description': 'Corte de cabelo masculino/feminino', 'duration_minutes': 60, 'price': 50.0},
        {'name': 'Manicure', 'description': 'Cuidados com as unhas das mãos', 'duration_minutes': 45, 'price': 30.0},
        {'name': 'Pedicure', 'description': 'Cuidados com as unhas dos pés', 'duration_minutes': 60, 'price': 35.0},
        {'name': 'Massagem', 'description': 'Massagem relaxante', 'duration_minutes': 90, 'price': 80.0},
        {'name': 'Consulta Médica', 'description': 'Consulta médica geral', 'duration_minutes': 30, 'price': 100.0}
    ]
    
    for service_data in default_services:
        if not ServiceType.query.filter_by(name=service_data['name']).first():
            service = ServiceType(**service_data)
            db.session.add(service)
    
    # Create default business hours (Monday to Friday, 9 AM to 6 PM)
    for day in range(5):  # Monday to Friday
        if not BusinessHours.query.filter_by(day_of_week=day).first():
            hours = BusinessHours(
                day_of_week=day,
                start_time=time(9, 0),  # 9:00 AM
                end_time=time(18, 0)    # 6:00 PM
            )
            db.session.add(hours)
    
    # Saturday (9 AM to 2 PM)
    if not BusinessHours.query.filter_by(day_of_week=5).first():
        hours = BusinessHours(
            day_of_week=5,
            start_time=time(9, 0),   # 9:00 AM
            end_time=time(14, 0)     # 2:00 PM
        )
        db.session.add(hours)
    
    db.session.commit()

with app.app_context():
    db.create_all()
    init_default_data()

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
    app.run(host='0.0.0.0', port=5001, debug=True)
