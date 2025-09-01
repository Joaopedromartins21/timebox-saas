import time
import random
from datetime import datetime
import re

class NotificationSender:
    """
    Simulador de envio de notificações para demonstração.
    Em produção, seria substituído por integrações reais (SendGrid, Twilio, etc.)
    """
    
    @staticmethod
    def send_email(recipient, subject, message):
        """
        Simula o envio de um email
        
        Args:
            recipient (str): Email do destinatário
            subject (str): Assunto do email
            message (str): Corpo do email
        
        Returns:
            dict: Resultado do envio simulado
        """
        
        # Simula tempo de processamento
        time.sleep(random.uniform(0.2, 1.0))
        
        # Valida formato do email
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, recipient):
            return {
                'success': False,
                'status': 'failed',
                'error': 'Invalid email format',
                'sent_at': datetime.utcnow().isoformat()
            }
        
        # Simula alta taxa de sucesso para emails
        success_rate = 0.95  # 95% de sucesso
        
        if random.random() < success_rate:
            return {
                'success': True,
                'status': 'sent',
                'message_id': f"email_{random.randint(100000, 999999)}",
                'sent_at': datetime.utcnow().isoformat()
            }
        else:
            error_messages = [
                'Recipient email not found',
                'Email service temporarily unavailable',
                'Message rejected by spam filter'
            ]
            
            return {
                'success': False,
                'status': 'failed',
                'error': random.choice(error_messages),
                'sent_at': datetime.utcnow().isoformat()
            }
    
    @staticmethod
    def send_sms(recipient, message):
        """
        Simula o envio de um SMS
        
        Args:
            recipient (str): Número de telefone do destinatário
            message (str): Corpo da mensagem
        
        Returns:
            dict: Resultado do envio simulado
        """
        
        # Simula tempo de processamento
        time.sleep(random.uniform(0.1, 0.5))
        
        # Valida formato do telefone (formato brasileiro simplificado)
        phone_pattern = r'^\+?55\d{10,11}$|^\d{10,11}$'
        if not re.match(phone_pattern, recipient.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')):
            return {
                'success': False,
                'status': 'failed',
                'error': 'Invalid phone number format',
                'sent_at': datetime.utcnow().isoformat()
            }
        
        # Simula boa taxa de sucesso para SMS
        success_rate = 0.90  # 90% de sucesso
        
        if random.random() < success_rate:
            return {
                'success': True,
                'status': 'sent',
                'message_id': f"sms_{random.randint(100000, 999999)}",
                'sent_at': datetime.utcnow().isoformat()
            }
        else:
            error_messages = [
                'Phone number not reachable',
                'SMS service temporarily unavailable',
                'Message too long'
            ]
            
            return {
                'success': False,
                'status': 'failed',
                'error': random.choice(error_messages),
                'sent_at': datetime.utcnow().isoformat()
            }
    
    @staticmethod
    def send_push_notification(recipient, title, message):
        """
        Simula o envio de uma notificação push
        
        Args:
            recipient (str): Token do dispositivo ou user ID
            title (str): Título da notificação
            message (str): Corpo da notificação
        
        Returns:
            dict: Resultado do envio simulado
        """
        
        # Simula tempo de processamento
        time.sleep(random.uniform(0.1, 0.3))
        
        # Simula boa taxa de sucesso para push notifications
        success_rate = 0.85  # 85% de sucesso
        
        if random.random() < success_rate:
            return {
                'success': True,
                'status': 'sent',
                'message_id': f"push_{random.randint(100000, 999999)}",
                'sent_at': datetime.utcnow().isoformat()
            }
        else:
            error_messages = [
                'Device token invalid',
                'Push service temporarily unavailable',
                'User has disabled notifications'
            ]
            
            return {
                'success': False,
                'status': 'failed',
                'error': random.choice(error_messages),
                'sent_at': datetime.utcnow().isoformat()
            }
    
    @staticmethod
    def get_delivery_status(message_id):
        """
        Simula a consulta de status de entrega
        
        Args:
            message_id (str): ID da mensagem
        
        Returns:
            dict: Status de entrega simulado
        """
        
        # Simula consulta
        time.sleep(random.uniform(0.1, 0.3))
        
        # Simula diferentes status de entrega
        statuses = ['delivered', 'pending', 'failed']
        weights = [0.8, 0.15, 0.05]  # 80% entregue, 15% pendente, 5% falhou
        
        status = random.choices(statuses, weights=weights)[0]
        
        result = {
            'message_id': message_id,
            'status': status,
            'checked_at': datetime.utcnow().isoformat()
        }
        
        if status == 'delivered':
            result['delivered_at'] = datetime.utcnow().isoformat()
        elif status == 'failed':
            result['error'] = 'Delivery failed after multiple attempts'
        
        return result

