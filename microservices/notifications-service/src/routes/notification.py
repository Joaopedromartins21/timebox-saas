from flask import Blueprint, jsonify, request
from datetime import datetime
import json
from src.models.notification import Notification, NotificationTemplate, db
from src.utils.auth import token_required, admin_required
from src.utils.notification_sender import NotificationSender
from src.utils.template_engine import TemplateEngine

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('/notifications/send', methods=['POST'])
@token_required
def send_notification():
    """Send a notification"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['user_id', 'type', 'recipient', 'message']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Validate notification type
        valid_types = ['email', 'sms', 'push']
        if data['type'] not in valid_types:
            return jsonify({'message': f'Invalid notification type. Must be one of: {valid_types}'}), 400
        
        # Create notification record
        notification = Notification(
            user_id=data['user_id'],
            type=data['type'],
            subject=data.get('subject'),
            message=data['message'],
            recipient=data['recipient'],
            event_type=data.get('event_type'),
            event_data=json.dumps(data.get('event_data', {})) if data.get('event_data') else None,
            status='pending'
        )
        
        db.session.add(notification)
        db.session.commit()
        
        # Send notification
        result = _send_notification_by_type(notification)
        
        # Update notification status
        if result['success']:
            notification.status = 'sent'
            notification.sent_at = datetime.utcnow()
        else:
            notification.status = 'failed'
            notification.error_message = result.get('error', 'Unknown error')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Notification processed',
            'notification': notification.to_dict(),
            'send_result': result
        }), 200 if result['success'] else 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error sending notification', 'error': str(e)}), 500

@notification_bp.route('/notifications/send-from-template', methods=['POST'])
@token_required
def send_notification_from_template():
    """Send a notification using a template"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['user_id', 'recipient', 'template_name', 'context']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Find template
        template = NotificationTemplate.query.filter_by(
            name=data['template_name'],
            is_active=True
        ).first()
        
        if not template:
            return jsonify({'message': 'Template not found or inactive'}), 404
        
        # Render template
        context = data['context']
        rendered_subject = None
        if template.subject_template:
            rendered_subject = TemplateEngine.render_template(template.subject_template, context)
        
        rendered_message = TemplateEngine.render_template(template.message_template, context)
        
        # Create notification record
        notification = Notification(
            user_id=data['user_id'],
            type=template.notification_type,
            subject=rendered_subject,
            message=rendered_message,
            recipient=data['recipient'],
            event_type=template.event_type,
            event_data=json.dumps(context),
            status='pending'
        )
        
        db.session.add(notification)
        db.session.commit()
        
        # Send notification
        result = _send_notification_by_type(notification)
        
        # Update notification status
        if result['success']:
            notification.status = 'sent'
            notification.sent_at = datetime.utcnow()
        else:
            notification.status = 'failed'
            notification.error_message = result.get('error', 'Unknown error')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Notification processed from template',
            'notification': notification.to_dict(),
            'send_result': result
        }), 200 if result['success'] else 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error sending notification from template', 'error': str(e)}), 500

@notification_bp.route('/notifications', methods=['GET'])
@token_required
def get_notifications():
    """Get user's notifications"""
    try:
        user_id = request.current_user['user_id']
        
        # Admin can see all notifications, users only their own
        if request.current_user.get('role') == 'admin':
            notifications = Notification.query.all()
        else:
            notifications = Notification.query.filter_by(user_id=user_id).all()
        
        return jsonify([notification.to_dict() for notification in notifications])
        
    except Exception as e:
        return jsonify({'message': 'Error fetching notifications', 'error': str(e)}), 500

@notification_bp.route('/notifications/<string:notification_id>', methods=['GET'])
@token_required
def get_notification(notification_id):
    """Get specific notification"""
    try:
        notification = Notification.query.get_or_404(notification_id)
        
        # Users can only access their own notifications unless they're admin
        if (request.current_user['user_id'] != notification.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        return jsonify(notification.to_dict())
        
    except Exception as e:
        return jsonify({'message': 'Error fetching notification', 'error': str(e)}), 500

@notification_bp.route('/notifications/<string:notification_id>/status', methods=['GET'])
@token_required
def get_notification_delivery_status(notification_id):
    """Get delivery status of a notification"""
    try:
        notification = Notification.query.get_or_404(notification_id)
        
        # Users can only check their own notifications unless they're admin
        if (request.current_user['user_id'] != notification.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        if notification.status != 'sent':
            return jsonify({
                'notification_id': notification_id,
                'status': notification.status,
                'message': 'Notification was not sent successfully'
            })
        
        # For demonstration, we'll simulate checking delivery status
        # In a real implementation, this would query the actual service providers
        delivery_status = NotificationSender.get_delivery_status(f"{notification.type}_{notification.id}")
        
        # Update notification if delivered
        if delivery_status['status'] == 'delivered' and not notification.delivered_at:
            notification.delivered_at = datetime.utcnow()
            db.session.commit()
        
        return jsonify({
            'notification_id': notification_id,
            'local_status': notification.status,
            'delivery_status': delivery_status
        })
        
    except Exception as e:
        return jsonify({'message': 'Error checking delivery status', 'error': str(e)}), 500

# Template management routes
@notification_bp.route('/notification-templates', methods=['GET'])
@token_required
@admin_required
def get_notification_templates():
    """Get all notification templates (admin only)"""
    try:
        templates = NotificationTemplate.query.all()
        return jsonify([template.to_dict() for template in templates])
    except Exception as e:
        return jsonify({'message': 'Error fetching templates', 'error': str(e)}), 500

@notification_bp.route('/notification-templates', methods=['POST'])
@token_required
@admin_required
def create_notification_template():
    """Create a new notification template (admin only)"""
    try:
        data = request.json
        
        required_fields = ['name', 'event_type', 'notification_type', 'message_template']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Check if template already exists
        existing_template = NotificationTemplate.query.filter_by(name=data['name']).first()
        if existing_template:
            return jsonify({'message': 'Template with this name already exists'}), 409
        
        template = NotificationTemplate(
            name=data['name'],
            event_type=data['event_type'],
            notification_type=data['notification_type'],
            subject_template=data.get('subject_template'),
            message_template=data['message_template']
        )
        
        db.session.add(template)
        db.session.commit()
        
        return jsonify({
            'message': 'Template created successfully',
            'template': template.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating template', 'error': str(e)}), 500

def _send_notification_by_type(notification):
    """Helper function to send notification based on type"""
    try:
        if notification.type == 'email':
            return NotificationSender.send_email(
                recipient=notification.recipient,
                subject=notification.subject or 'Notification',
                message=notification.message
            )
        elif notification.type == 'sms':
            return NotificationSender.send_sms(
                recipient=notification.recipient,
                message=notification.message
            )
        elif notification.type == 'push':
            return NotificationSender.send_push_notification(
                recipient=notification.recipient,
                title=notification.subject or 'Notification',
                message=notification.message
            )
        else:
            return {
                'success': False,
                'error': f'Unsupported notification type: {notification.type}'
            }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

