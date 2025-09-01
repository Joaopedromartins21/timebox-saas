import random
import time
import uuid
from datetime import datetime

class PaymentGatewaySimulator:
    """
    Simulador de gateway de pagamento para demonstração.
    Em produção, seria substituído por integração real (Stripe, Mercado Pago, etc.)
    """
    
    @staticmethod
    def process_payment(amount, currency, payment_method, card_data=None):
        """
        Simula o processamento de um pagamento
        
        Args:
            amount (float): Valor do pagamento
            currency (str): Moeda (BRL, USD, etc.)
            payment_method (str): Método de pagamento
            card_data (dict): Dados do cartão (simulado)
        
        Returns:
            dict: Resposta do gateway simulado
        """
        
        # Simula tempo de processamento
        time.sleep(random.uniform(0.5, 2.0))
        
        # Gera ID de transação único
        transaction_id = f"txn_{uuid.uuid4().hex[:12]}"
        
        # Simula diferentes cenários de resposta
        success_rate = 0.85  # 85% de sucesso
        
        if random.random() < success_rate:
            # Pagamento bem-sucedido
            return {
                'success': True,
                'transaction_id': transaction_id,
                'status': 'success',
                'message': 'Payment processed successfully',
                'gateway_reference': f"gw_{uuid.uuid4().hex[:8]}",
                'processed_at': datetime.utcnow().isoformat(),
                'amount': amount,
                'currency': currency,
                'payment_method': payment_method
            }
        else:
            # Simula falha no pagamento
            error_messages = [
                'Insufficient funds',
                'Card declined',
                'Invalid card number',
                'Expired card',
                'Gateway timeout'
            ]
            
            return {
                'success': False,
                'transaction_id': transaction_id,
                'status': 'failed',
                'message': random.choice(error_messages),
                'error_code': f"E{random.randint(1000, 9999)}",
                'processed_at': datetime.utcnow().isoformat(),
                'amount': amount,
                'currency': currency,
                'payment_method': payment_method
            }
    
    @staticmethod
    def refund_payment(transaction_id, amount=None):
        """
        Simula o estorno de um pagamento
        
        Args:
            transaction_id (str): ID da transação original
            amount (float): Valor a ser estornado (None para estorno total)
        
        Returns:
            dict: Resposta do estorno simulado
        """
        
        # Simula tempo de processamento
        time.sleep(random.uniform(0.3, 1.0))
        
        # Gera ID de estorno único
        refund_id = f"ref_{uuid.uuid4().hex[:12]}"
        
        # Simula alta taxa de sucesso para estornos
        success_rate = 0.95  # 95% de sucesso
        
        if random.random() < success_rate:
            return {
                'success': True,
                'refund_id': refund_id,
                'original_transaction_id': transaction_id,
                'status': 'refunded',
                'message': 'Refund processed successfully',
                'processed_at': datetime.utcnow().isoformat(),
                'amount': amount
            }
        else:
            return {
                'success': False,
                'refund_id': refund_id,
                'original_transaction_id': transaction_id,
                'status': 'refund_failed',
                'message': 'Refund could not be processed',
                'error_code': f"R{random.randint(1000, 9999)}",
                'processed_at': datetime.utcnow().isoformat()
            }
    
    @staticmethod
    def get_payment_status(transaction_id):
        """
        Consulta o status de um pagamento
        
        Args:
            transaction_id (str): ID da transação
        
        Returns:
            dict: Status atual do pagamento
        """
        
        # Simula consulta ao gateway
        time.sleep(random.uniform(0.1, 0.5))
        
        # Para demonstração, retorna status aleatório
        statuses = ['pending', 'processing', 'success', 'failed']
        
        return {
            'transaction_id': transaction_id,
            'status': random.choice(statuses),
            'last_updated': datetime.utcnow().isoformat()
        }

