import re
from datetime import datetime

class TemplateEngine:
    """
    Engine simples para processamento de templates de notificação
    """
    
    @staticmethod
    def render_template(template, context):
        """
        Renderiza um template com o contexto fornecido
        
        Args:
            template (str): Template com placeholders no formato {{variable}}
            context (dict): Dicionário com as variáveis para substituição
        
        Returns:
            str: Template renderizado
        """
        
        if not template:
            return ""
        
        rendered = template
        
        # Encontra todos os placeholders no formato {{variable}}
        placeholders = re.findall(r'\{\{([^}]+)\}\}', template)
        
        for placeholder in placeholders:
            placeholder = placeholder.strip()
            
            # Suporte para variáveis aninhadas usando ponto (ex: user.name)
            value = TemplateEngine._get_nested_value(context, placeholder)
            
            if value is not None:
                # Converte para string se necessário
                if isinstance(value, datetime):
                    value = value.strftime('%d/%m/%Y %H:%M')
                elif not isinstance(value, str):
                    value = str(value)
                
                rendered = rendered.replace(f'{{{{{placeholder}}}}}', value)
            else:
                # Se a variável não existe, mantém o placeholder ou substitui por string vazia
                rendered = rendered.replace(f'{{{{{placeholder}}}}}', f'[{placeholder}]')
        
        return rendered
    
    @staticmethod
    def _get_nested_value(context, key):
        """
        Obtém valor de uma chave aninhada (ex: user.name)
        
        Args:
            context (dict): Contexto com os dados
            key (str): Chave que pode ser aninhada
        
        Returns:
            any: Valor encontrado ou None
        """
        
        keys = key.split('.')
        value = context
        
        try:
            for k in keys:
                if isinstance(value, dict):
                    value = value[k]
                else:
                    # Se não é um dict, tenta acessar como atributo
                    value = getattr(value, k)
            return value
        except (KeyError, AttributeError, TypeError):
            return None
    
    @staticmethod
    def get_default_templates():
        """
        Retorna templates padrão para diferentes tipos de eventos
        
        Returns:
            list: Lista de templates padrão
        """
        
        return [
            {
                'name': 'schedule_created_email',
                'event_type': 'schedule_created',
                'notification_type': 'email',
                'subject_template': 'Agendamento Confirmado - {{service_type}}',
                'message_template': '''
Olá {{user_name}},

Seu agendamento foi confirmado com sucesso!

Detalhes do agendamento:
- Serviço: {{service_type}}
- Data: {{date}}
- Horário: {{time}}
- Status: {{status}}

Em caso de dúvidas, entre em contato conosco.

Atenciosamente,
Equipe TimeBox
                '''.strip()
            },
            {
                'name': 'schedule_created_sms',
                'event_type': 'schedule_created',
                'notification_type': 'sms',
                'subject_template': None,
                'message_template': 'TimeBox: Agendamento confirmado para {{service_type}} em {{date}} às {{time}}. Obrigado!'
            },
            {
                'name': 'schedule_cancelled_email',
                'event_type': 'schedule_cancelled',
                'notification_type': 'email',
                'subject_template': 'Agendamento Cancelado - {{service_type}}',
                'message_template': '''
Olá {{user_name}},

Seu agendamento foi cancelado.

Detalhes do agendamento cancelado:
- Serviço: {{service_type}}
- Data: {{date}}
- Horário: {{time}}

Se você não solicitou este cancelamento, entre em contato conosco.

Atenciosamente,
Equipe TimeBox
                '''.strip()
            },
            {
                'name': 'schedule_cancelled_sms',
                'event_type': 'schedule_cancelled',
                'notification_type': 'sms',
                'subject_template': None,
                'message_template': 'TimeBox: Agendamento para {{service_type}} em {{date}} às {{time}} foi cancelado.'
            },
            {
                'name': 'payment_processed_email',
                'event_type': 'payment_processed',
                'notification_type': 'email',
                'subject_template': 'Pagamento Processado - {{amount}} {{currency}}',
                'message_template': '''
Olá {{user_name}},

Seu pagamento foi processado com sucesso!

Detalhes do pagamento:
- Valor: {{amount}} {{currency}}
- Método: {{payment_method}}
- Status: {{status}}
- ID da Transação: {{transaction_id}}

Obrigado por escolher nossos serviços!

Atenciosamente,
Equipe TimeBox
                '''.strip()
            },
            {
                'name': 'schedule_reminder_email',
                'event_type': 'schedule_reminder',
                'notification_type': 'email',
                'subject_template': 'Lembrete: Agendamento Amanhã - {{service_type}}',
                'message_template': '''
Olá {{user_name}},

Este é um lembrete sobre seu agendamento para amanhã:

- Serviço: {{service_type}}
- Data: {{date}}
- Horário: {{time}}

Não se esqueça! Estamos esperando por você.

Atenciosamente,
Equipe TimeBox
                '''.strip()
            },
            {
                'name': 'schedule_reminder_sms',
                'event_type': 'schedule_reminder',
                'notification_type': 'sms',
                'subject_template': None,
                'message_template': 'TimeBox: Lembrete - Você tem agendamento amanhã para {{service_type}} às {{time}}. Até lá!'
            }
        ]

