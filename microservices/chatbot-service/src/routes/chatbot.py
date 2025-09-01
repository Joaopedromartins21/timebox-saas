from flask import Blueprint, jsonify, request
from datetime import datetime
import uuid
from src.models.conversation import Conversation, Message, Intent, db
from src.utils.nlp_processor import NLPProcessor
from src.utils.appointment_handler import AppointmentHandler

chatbot_bp = Blueprint('chatbot', __name__)

# Inicializar processadores
nlp_processor = NLPProcessor()
appointment_handler = AppointmentHandler()

@chatbot_bp.route('/chat/message', methods=['POST'])
def process_message():
    """Process a chat message and return bot response"""
    try:
        data = request.json
        
        # Validate required fields
        if not data.get('message'):
            return jsonify({'message': 'Message is required'}), 400
        
        user_message = data['message']
        session_id = data.get('session_id', str(uuid.uuid4()))
        user_id = data.get('user_id')  # Optional for authenticated users
        
        # Get or create conversation
        conversation = get_or_create_conversation(session_id, user_id)
        
        # Save user message
        user_msg = Message(
            conversation_id=conversation.id,
            sender='user',
            message=user_message
        )
        db.session.add(user_msg)
        
        # Process message with NLP
        context = conversation.get_context()
        nlp_result = nlp_processor.process_message(user_message, context)
        
        # Update user message with NLP results
        user_msg.intent = nlp_result['intent']
        user_msg.confidence = nlp_result['confidence']
        user_msg.set_entities(nlp_result['entities'])
        
        # Handle special intents that require API calls
        bot_response = nlp_result['response']
        action_result = None
        
        if nlp_result['intent'] == 'schedule_appointment':
            action_result = handle_schedule_appointment(nlp_result, context, user_id)
            if action_result:
                bot_response = action_result['message']
        
        elif nlp_result['intent'] == 'check_availability':
            action_result = handle_check_availability(nlp_result, context)
            if action_result:
                bot_response = action_result['message']
        
        elif nlp_result['intent'] == 'cancel_appointment':
            action_result = handle_cancel_appointment(nlp_result, context, user_id)
            if action_result:
                bot_response = action_result['message']
        
        elif nlp_result['intent'] == 'get_info' and 'serviços' in user_message.lower():
            action_result = handle_get_services()
            if action_result:
                bot_response = action_result['message']
        
        # Save bot response
        bot_msg = Message(
            conversation_id=conversation.id,
            sender='bot',
            message=bot_response
        )
        db.session.add(bot_msg)
        
        # Update conversation context
        for key, value in nlp_result['context_updates'].items():
            conversation.update_context(key, value)
        
        conversation.updated_at = datetime.utcnow()
        db.session.commit()
        
        response_data = {
            'message': bot_response,
            'session_id': session_id,
            'intent': nlp_result['intent'],
            'confidence': nlp_result['confidence'],
            'entities': nlp_result['entities']
        }
        
        # Add action result if available
        if action_result:
            response_data['action_result'] = action_result
        
        return jsonify(response_data)
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error processing message', 'error': str(e)}), 500

@chatbot_bp.route('/chat/conversation/<string:session_id>', methods=['GET'])
def get_conversation(session_id):
    """Get conversation history"""
    try:
        conversation = Conversation.query.filter_by(session_id=session_id).first()
        
        if not conversation:
            return jsonify({'message': 'Conversation not found'}), 404
        
        messages = [msg.to_dict() for msg in conversation.messages]
        
        return jsonify({
            'conversation': conversation.to_dict(),
            'messages': messages
        })
        
    except Exception as e:
        return jsonify({'message': 'Error fetching conversation', 'error': str(e)}), 500

@chatbot_bp.route('/chat/conversations', methods=['GET'])
def get_user_conversations():
    """Get user's conversations (requires authentication)"""
    try:
        # This would typically require authentication
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({'message': 'User ID is required'}), 400
        
        conversations = Conversation.query.filter_by(user_id=user_id).all()
        
        return jsonify([conv.to_dict() for conv in conversations])
        
    except Exception as e:
        return jsonify({'message': 'Error fetching conversations', 'error': str(e)}), 500

@chatbot_bp.route('/chat/intents', methods=['GET'])
def get_intents():
    """Get available intents (admin only)"""
    try:
        intents = Intent.query.filter_by(is_active=True).all()
        return jsonify([intent.to_dict() for intent in intents])
    except Exception as e:
        return jsonify({'message': 'Error fetching intents', 'error': str(e)}), 500

@chatbot_bp.route('/chat/intents', methods=['POST'])
def create_intent():
    """Create new intent (admin only)"""
    try:
        data = request.json
        
        required_fields = ['name', 'patterns', 'responses']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Check if intent already exists
        existing_intent = Intent.query.filter_by(name=data['name']).first()
        if existing_intent:
            return jsonify({'message': 'Intent with this name already exists'}), 409
        
        intent = Intent(
            name=data['name'],
            description=data.get('description'),
            action=data.get('action')
        )
        
        intent.set_patterns(data['patterns'])
        intent.set_responses(data['responses'])
        
        db.session.add(intent)
        db.session.commit()
        
        return jsonify({
            'message': 'Intent created successfully',
            'intent': intent.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating intent', 'error': str(e)}), 500

def get_or_create_conversation(session_id, user_id=None):
    """Get existing conversation or create new one"""
    conversation = Conversation.query.filter_by(session_id=session_id).first()
    
    if not conversation:
        conversation = Conversation(
            session_id=session_id,
            user_id=user_id,
            status='active'
        )
        conversation.set_context({})
        db.session.add(conversation)
        db.session.flush()  # Get ID without committing
    
    return conversation

def handle_schedule_appointment(nlp_result, context, user_id=None):
    """Handle appointment scheduling intent"""
    entities = nlp_result['entities']
    
    # Check if we have all required information
    service_type = entities.get('service_type') or context.get('service_type')
    date = entities.get('date') or context.get('date')
    time = entities.get('time') or context.get('time')
    
    if not service_type:
        # Get available services
        services_result = appointment_handler.get_service_types()
        if services_result['success']:
            services = services_result['services']
            service_names = [s['name'] for s in services[:5]]
            return {
                'message': f"Que tipo de serviço você gostaria? Temos: {', '.join(service_names)}",
                'services': services
            }
        else:
            return {'message': 'Que tipo de serviço você gostaria agendar?'}
    
    if not date:
        return {'message': 'Para que data você gostaria agendar?'}
    
    if not time:
        # Check available slots
        slots_result = appointment_handler.get_available_slots(date, service_type)
        if slots_result['success']:
            slots_message = appointment_handler.format_available_slots_message(slots_result['available_slots'])
            return {
                'message': slots_message,
                'available_slots': slots_result['available_slots']
            }
        else:
            return {'message': slots_result['message']}
    
    # If we have all info, try to create appointment
    if user_id:
        # User is authenticated
        appointment_data = {
            'service_type': service_type,
            'date': date,
            'time': time,
            'notes': f'Agendado via chatbot'
        }
        
        result = appointment_handler.create_appointment(appointment_data, user_id)
        return result
    else:
        # Need user information
        phone = entities.get('phone') or context.get('phone')
        name = entities.get('name') or context.get('name')
        
        if not phone:
            return {'message': 'Para finalizar o agendamento, preciso do seu telefone.'}
        
        if not name:
            return {'message': 'E qual é o seu nome?'}
        
        # Try to find existing user or create guest user
        user_result = appointment_handler.find_user_by_phone(phone)
        
        if not user_result['success']:
            # Create guest user
            user_data = {
                'username': name,
                'phone': phone,
                'email': entities.get('email', f'{phone}@guest.timebox.com')
            }
            
            user_result = appointment_handler.create_guest_user(user_data)
            
            if not user_result['success']:
                return {'message': user_result['message']}
        
        # Create appointment with user token
        appointment_data = {
            'service_type': service_type,
            'date': date,
            'time': time,
            'notes': f'Agendado via chatbot por {name}'
        }
        
        result = appointment_handler.create_appointment(appointment_data, user_result.get('token'))
        return result

def handle_check_availability(nlp_result, context):
    """Handle availability check intent"""
    entities = nlp_result['entities']
    
    date = entities.get('date') or context.get('date')
    service_type = entities.get('service_type') or context.get('service_type')
    
    if not date:
        return {'message': 'Para que data você gostaria verificar a disponibilidade?'}
    
    if not service_type:
        return {'message': 'Para qual tipo de serviço?'}
    
    result = appointment_handler.get_available_slots(date, service_type)
    
    if result['success']:
        message = appointment_handler.format_available_slots_message(result['available_slots'])
        return {
            'message': message,
            'available_slots': result['available_slots']
        }
    else:
        return {'message': result['message']}

def handle_cancel_appointment(nlp_result, context, user_id=None):
    """Handle appointment cancellation intent"""
    if not user_id:
        return {'message': 'Para cancelar um agendamento, você precisa estar logado ou fornecer seus dados.'}
    
    # Get user appointments
    result = appointment_handler.get_user_appointments(user_id)
    
    if result['success']:
        schedules = result['schedules']
        active_schedules = [s for s in schedules if s.get('status') in ['pending', 'confirmed']]
        
        if not active_schedules:
            return {'message': 'Você não tem agendamentos ativos para cancelar.'}
        
        message = appointment_handler.format_appointments_message(active_schedules)
        message += "\n\nQual agendamento você gostaria de cancelar? Me informe o número ou a data."
        
        return {
            'message': message,
            'appointments': active_schedules
        }
    else:
        return {'message': result['message']}

def handle_get_services():
    """Handle get services info intent"""
    result = appointment_handler.get_service_types()
    
    if result['success']:
        services = result['services']
        message = "Nossos serviços disponíveis:\n"
        
        for service in services[:5]:
            message += f"• {service['name']} - R$ {service['price']:.2f} ({service['duration_minutes']}min)\n"
        
        if len(services) > 5:
            message += f"... e mais {len(services) - 5} serviços."
        
        message += "\n\nQual serviço você gostaria de agendar?"
        
        return {
            'message': message,
            'services': services
        }
    else:
        return {'message': result['message']}

