import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.payment import db, PaymentMethod
from src.routes.payment import payment_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app)

app.register_blueprint(payment_bp, url_prefix='/api/v1')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def init_default_data():
    """Initialize default payment methods"""
    default_methods = [
        {'name': 'credit_card', 'display_name': 'Cartão de Crédito', 'processing_fee_percent': 3.5},
        {'name': 'debit_card', 'display_name': 'Cartão de Débito', 'processing_fee_percent': 2.0},
        {'name': 'pix', 'display_name': 'PIX', 'processing_fee_percent': 0.5},
        {'name': 'cash', 'display_name': 'Dinheiro', 'processing_fee_percent': 0.0}
    ]
    
    for method_data in default_methods:
        if not PaymentMethod.query.filter_by(name=method_data['name']).first():
            method = PaymentMethod(**method_data)
            db.session.add(method)
    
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
    app.run(host='0.0.0.0', port=5002, debug=True)
