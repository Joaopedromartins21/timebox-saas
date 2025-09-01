from flask import Blueprint, jsonify, request
from datetime import datetime
from src.models.payment import Payment, PaymentMethod, db
from src.utils.auth import token_required, admin_required
from src.utils.payment_gateway import PaymentGatewaySimulator
import uuid

payment_bp = Blueprint('payment', __name__)

@payment_bp.route('/payments/process', methods=['POST'])
@token_required
def process_payment():
    """Process a payment for a schedule"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['schedule_id', 'amount', 'payment_method']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Validate amount
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({'message': 'Amount must be greater than 0'}), 400
        
        # Validate payment method
        payment_method = PaymentMethod.query.filter_by(
            name=data['payment_method'], 
            is_active=True
        ).first()
        
        if not payment_method:
            return jsonify({'message': 'Invalid payment method'}), 400
        
        # Generate unique transaction ID
        transaction_id = f"pay_{uuid.uuid4().hex[:16]}"
        
        # Create payment record
        payment = Payment(
            transaction_id=transaction_id,
            schedule_id=data['schedule_id'],
            user_id=request.current_user['user_id'],
            amount=amount,
            currency=data.get('currency', 'BRL'),
            payment_method=data['payment_method'],
            status='processing'
        )
        
        db.session.add(payment)
        db.session.commit()
        
        # Process payment through gateway
        gateway_response = PaymentGatewaySimulator.process_payment(
            amount=amount,
            currency=payment.currency,
            payment_method=data['payment_method'],
            card_data=data.get('card_data')
        )
        
        # Update payment with gateway response
        payment.gateway_response = str(gateway_response)
        payment.processed_at = datetime.utcnow()
        
        if gateway_response['success']:
            payment.status = 'success'
            message = 'Payment processed successfully'
            status_code = 200
        else:
            payment.status = 'failed'
            message = f"Payment failed: {gateway_response['message']}"
            status_code = 400
        
        db.session.commit()
        
        return jsonify({
            'message': message,
            'payment': payment.to_dict(),
            'gateway_response': gateway_response
        }), status_code
        
    except ValueError:
        return jsonify({'message': 'Invalid amount format'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error processing payment', 'error': str(e)}), 500

@payment_bp.route('/payments/<string:payment_id>', methods=['GET'])
@token_required
def get_payment(payment_id):
    """Get payment details"""
    try:
        payment = Payment.query.get_or_404(payment_id)
        
        # Users can only access their own payments unless they're admin
        if (request.current_user['user_id'] != payment.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        return jsonify(payment.to_dict())
        
    except Exception as e:
        return jsonify({'message': 'Error fetching payment', 'error': str(e)}), 500

@payment_bp.route('/payments', methods=['GET'])
@token_required
def get_payments():
    """Get user's payments"""
    try:
        user_id = request.current_user['user_id']
        
        # Admin can see all payments, users only their own
        if request.current_user.get('role') == 'admin':
            payments = Payment.query.all()
        else:
            payments = Payment.query.filter_by(user_id=user_id).all()
        
        return jsonify([payment.to_dict() for payment in payments])
        
    except Exception as e:
        return jsonify({'message': 'Error fetching payments', 'error': str(e)}), 500

@payment_bp.route('/payments/<string:payment_id>/refund', methods=['POST'])
@token_required
def refund_payment(payment_id):
    """Refund a payment"""
    try:
        payment = Payment.query.get_or_404(payment_id)
        
        # Only admin or the payment owner can request refund
        if (request.current_user['user_id'] != payment.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        if payment.status != 'success':
            return jsonify({'message': 'Only successful payments can be refunded'}), 400
        
        if payment.status == 'refunded':
            return jsonify({'message': 'Payment already refunded'}), 400
        
        data = request.json or {}
        refund_amount = data.get('amount', payment.amount)
        
        # Validate refund amount
        if refund_amount > payment.amount:
            return jsonify({'message': 'Refund amount cannot exceed original payment'}), 400
        
        # Process refund through gateway
        gateway_response = PaymentGatewaySimulator.refund_payment(
            transaction_id=payment.transaction_id,
            amount=refund_amount
        )
        
        if gateway_response['success']:
            payment.status = 'refunded'
            payment.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Refund processed successfully',
                'payment': payment.to_dict(),
                'refund_response': gateway_response
            })
        else:
            return jsonify({
                'message': f"Refund failed: {gateway_response['message']}",
                'refund_response': gateway_response
            }), 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error processing refund', 'error': str(e)}), 500

@payment_bp.route('/payments/<string:payment_id>/status', methods=['GET'])
@token_required
def get_payment_status(payment_id):
    """Get current payment status from gateway"""
    try:
        payment = Payment.query.get_or_404(payment_id)
        
        # Users can only check their own payments unless they're admin
        if (request.current_user['user_id'] != payment.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        # Query gateway for current status
        gateway_status = PaymentGatewaySimulator.get_payment_status(payment.transaction_id)
        
        return jsonify({
            'payment_id': payment_id,
            'local_status': payment.status,
            'gateway_status': gateway_status
        })
        
    except Exception as e:
        return jsonify({'message': 'Error checking payment status', 'error': str(e)}), 500

# Payment Methods routes
@payment_bp.route('/payment-methods', methods=['GET'])
def get_payment_methods():
    """Get all active payment methods"""
    try:
        methods = PaymentMethod.query.filter_by(is_active=True).all()
        return jsonify([method.to_dict() for method in methods])
    except Exception as e:
        return jsonify({'message': 'Error fetching payment methods', 'error': str(e)}), 500

@payment_bp.route('/payment-methods', methods=['POST'])
@token_required
@admin_required
def create_payment_method():
    """Create a new payment method (admin only)"""
    try:
        data = request.json
        
        if not data.get('name') or not data.get('display_name'):
            return jsonify({'message': 'Name and display_name are required'}), 400
        
        # Check if payment method already exists
        existing_method = PaymentMethod.query.filter_by(name=data['name']).first()
        if existing_method:
            return jsonify({'message': 'Payment method already exists'}), 409
        
        method = PaymentMethod(
            name=data['name'],
            display_name=data['display_name'],
            processing_fee_percent=data.get('processing_fee_percent', 0.0)
        )
        
        db.session.add(method)
        db.session.commit()
        
        return jsonify({
            'message': 'Payment method created successfully',
            'method': method.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating payment method', 'error': str(e)}), 500

