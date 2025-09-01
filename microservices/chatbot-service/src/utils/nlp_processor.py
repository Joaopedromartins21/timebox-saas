import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import openai
import os

class NLPProcessor:
    """
    Processador de linguagem natural para o chatbot.
    Utiliza OpenAI GPT para processamento avançado e regras simples para casos básicos.
    """
    
    def __init__(self):
        self.openai_client = openai.OpenAI(
            api_key=os.getenv('OPENAI_API_KEY'),
            base_url=os.getenv('OPENAI_API_BASE')
        )
        
        # Padrões de regex para extração de entidades
        self.patterns = {
            'date': [
                r'(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})',  # DD/MM/YYYY ou DD-MM-YYYY
                r'(\d{4})[\/\-](\d{1,2})[\/\-](\d{1,2})',  # YYYY/MM/DD ou YYYY-MM-DD
                r'(hoje|amanhã|depois de amanhã)',
                r'(segunda|terça|quarta|quinta|sexta|sábado|domingo)',
                r'(\d{1,2})\s+de\s+(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)',
            ],
            'time': [
                r'(\d{1,2}):(\d{2})',  # HH:MM
                r'(\d{1,2})h(\d{2})?',  # 14h30 ou 14h
                r'(\d{1,2})\s*(da manhã|da tarde|da noite)',
            ],
            'service_type': [
                r'(corte|cabelo|barba|manicure|pedicure|massagem|consulta|exame)',
                r'(médico|dentista|fisioterapeuta|psicólogo)',
                r'(salão|clínica|consultório)',
            ],
            'phone': [
                r'\(?\d{2}\)?\s*\d{4,5}[-\s]?\d{4}',  # Telefone brasileiro
            ],
            'email': [
                r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            ]
        }
        
        # Mapeamento de intenções
        self.intent_patterns = {
            'greeting': [
                r'(oi|olá|boa tarde|bom dia|boa noite|hey|hello)',
                r'(tudo bem|como vai|oi tudo bem)',
            ],
            'schedule_appointment': [
                r'(agendar|marcar|quero marcar|preciso agendar)',
                r'(consulta|horário|agendamento)',
                r'(disponível|vago|livre)',
            ],
            'cancel_appointment': [
                r'(cancelar|desmarcar|não posso mais)',
                r'(cancelamento|desmarcação)',
            ],
            'check_availability': [
                r'(disponível|horários|vagas|livre)',
                r'(que horas|quando|horário)',
            ],
            'get_info': [
                r'(informação|info|sobre|como funciona)',
                r'(preço|valor|quanto custa)',
                r'(endereço|localização|onde fica)',
            ],
            'goodbye': [
                r'(tchau|até logo|obrigado|valeu|bye)',
                r'(até mais|falou|flw)',
            ]
        }

    def process_message(self, message: str, context: Dict = None) -> Dict:
        """
        Processa uma mensagem e retorna intent, entidades e resposta.
        
        Args:
            message (str): Mensagem do usuário
            context (Dict): Contexto da conversa
            
        Returns:
            Dict: Resultado do processamento
        """
        
        message = message.lower().strip()
        context = context or {}
        
        # Detectar intenção
        intent, confidence = self.detect_intent(message)
        
        # Extrair entidades
        entities = self.extract_entities(message)
        
        # Gerar resposta baseada na intenção
        response = self.generate_response(intent, entities, context, message)
        
        return {
            'intent': intent,
            'confidence': confidence,
            'entities': entities,
            'response': response,
            'context_updates': self._get_context_updates(intent, entities, context)
        }

    def detect_intent(self, message: str) -> Tuple[str, float]:
        """
        Detecta a intenção da mensagem.
        
        Args:
            message (str): Mensagem do usuário
            
        Returns:
            Tuple[str, float]: Intenção e confiança
        """
        
        message_lower = message.lower()
        
        # Verificar padrões de intenção
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    return intent, 0.8
        
        # Se não encontrou padrão específico, usar OpenAI para classificação
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """Você é um classificador de intenções para um chatbot de agendamento.
                        Classifique a mensagem do usuário em uma das seguintes intenções:
                        - greeting: cumprimentos
                        - schedule_appointment: agendar consulta/serviço
                        - cancel_appointment: cancelar agendamento
                        - check_availability: verificar disponibilidade
                        - get_info: pedir informações
                        - goodbye: despedida
                        - other: outras intenções
                        
                        Responda apenas com o nome da intenção."""
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                max_tokens=50,
                temperature=0.1
            )
            
            intent = response.choices[0].message.content.strip().lower()
            return intent, 0.9
            
        except Exception as e:
            print(f"Erro na classificação OpenAI: {e}")
            return 'other', 0.3

    def extract_entities(self, message: str) -> Dict:
        """
        Extrai entidades da mensagem.
        
        Args:
            message (str): Mensagem do usuário
            
        Returns:
            Dict: Entidades extraídas
        """
        
        entities = {}
        
        # Extrair data
        date_entity = self._extract_date(message)
        if date_entity:
            entities['date'] = date_entity
        
        # Extrair horário
        time_entity = self._extract_time(message)
        if time_entity:
            entities['time'] = time_entity
        
        # Extrair tipo de serviço
        service_entity = self._extract_service_type(message)
        if service_entity:
            entities['service_type'] = service_entity
        
        # Extrair telefone
        phone_entity = self._extract_phone(message)
        if phone_entity:
            entities['phone'] = phone_entity
        
        # Extrair email
        email_entity = self._extract_email(message)
        if email_entity:
            entities['email'] = email_entity
        
        return entities

    def _extract_date(self, message: str) -> Optional[str]:
        """Extrai data da mensagem"""
        
        # Verificar palavras-chave
        if 'hoje' in message:
            return datetime.now().strftime('%Y-%m-%d')
        elif 'amanhã' in message:
            return (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        elif 'depois de amanhã' in message:
            return (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        
        # Verificar padrões de data
        for pattern in self.patterns['date']:
            match = re.search(pattern, message)
            if match:
                if len(match.groups()) >= 3:  # DD/MM/YYYY
                    day, month, year = match.groups()[:3]
                    try:
                        date_obj = datetime(int(year), int(month), int(day))
                        return date_obj.strftime('%Y-%m-%d')
                    except ValueError:
                        continue
        
        return None

    def _extract_time(self, message: str) -> Optional[str]:
        """Extrai horário da mensagem"""
        
        for pattern in self.patterns['time']:
            match = re.search(pattern, message)
            if match:
                if ':' in match.group():
                    return match.group()
                elif 'h' in match.group():
                    time_str = match.group().replace('h', ':')
                    if ':' not in time_str:
                        time_str += ':00'
                    return time_str
        
        return None

    def _extract_service_type(self, message: str) -> Optional[str]:
        """Extrai tipo de serviço da mensagem"""
        
        service_map = {
            'corte': 'Corte de Cabelo',
            'cabelo': 'Corte de Cabelo',
            'barba': 'Barba',
            'manicure': 'Manicure',
            'pedicure': 'Pedicure',
            'massagem': 'Massagem',
            'consulta': 'Consulta Médica',
            'exame': 'Exame',
            'médico': 'Consulta Médica',
            'dentista': 'Consulta Odontológica',
            'fisioterapeuta': 'Fisioterapia',
            'psicólogo': 'Consulta Psicológica'
        }
        
        for keyword, service in service_map.items():
            if keyword in message.lower():
                return service
        
        return None

    def _extract_phone(self, message: str) -> Optional[str]:
        """Extrai telefone da mensagem"""
        
        for pattern in self.patterns['phone']:
            match = re.search(pattern, message)
            if match:
                return match.group()
        
        return None

    def _extract_email(self, message: str) -> Optional[str]:
        """Extrai email da mensagem"""
        
        for pattern in self.patterns['email']:
            match = re.search(pattern, message)
            if match:
                return match.group()
        
        return None

    def generate_response(self, intent: str, entities: Dict, context: Dict, original_message: str) -> str:
        """
        Gera resposta baseada na intenção e entidades.
        
        Args:
            intent (str): Intenção detectada
            entities (Dict): Entidades extraídas
            context (Dict): Contexto da conversa
            original_message (str): Mensagem original
            
        Returns:
            str: Resposta gerada
        """
        
        if intent == 'greeting':
            return "Olá! Bem-vindo ao TimeBox. Como posso ajudá-lo hoje? Posso ajudar você a agendar um serviço."
        
        elif intent == 'schedule_appointment':
            return self._handle_schedule_appointment(entities, context)
        
        elif intent == 'cancel_appointment':
            return "Para cancelar um agendamento, preciso de algumas informações. Você pode me fornecer o número do seu agendamento ou seus dados pessoais?"
        
        elif intent == 'check_availability':
            if entities.get('date'):
                return f"Vou verificar a disponibilidade para {entities['date']}. Que tipo de serviço você gostaria?"
            else:
                return "Para verificar disponibilidade, preciso saber a data desejada. Que dia você gostaria?"
        
        elif intent == 'get_info':
            return "Posso fornecer informações sobre nossos serviços, preços e horários. O que você gostaria de saber especificamente?"
        
        elif intent == 'goodbye':
            return "Obrigado por usar o TimeBox! Tenha um ótimo dia!"
        
        else:
            # Usar OpenAI para resposta mais natural
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {
                            "role": "system",
                            "content": """Você é um assistente virtual do TimeBox, uma plataforma de agendamento.
                            Seja útil, amigável e sempre tente direcionar a conversa para agendamentos.
                            Mantenha as respostas concisas e práticas."""
                        },
                        {
                            "role": "user",
                            "content": original_message
                        }
                    ],
                    max_tokens=150,
                    temperature=0.7
                )
                
                return response.choices[0].message.content.strip()
                
            except Exception as e:
                print(f"Erro na geração de resposta OpenAI: {e}")
                return "Desculpe, não entendi completamente. Posso ajudá-lo a agendar um serviço?"

    def _handle_schedule_appointment(self, entities: Dict, context: Dict) -> str:
        """Lida com intenção de agendamento"""
        
        missing_info = []
        
        if not entities.get('service_type') and not context.get('service_type'):
            missing_info.append("tipo de serviço")
        
        if not entities.get('date') and not context.get('date'):
            missing_info.append("data")
        
        if not entities.get('time') and not context.get('time'):
            missing_info.append("horário")
        
        if missing_info:
            if len(missing_info) == 1:
                return f"Para agendar, preciso saber o {missing_info[0]}. Pode me informar?"
            else:
                return f"Para agendar, preciso saber: {', '.join(missing_info)}. Pode me informar?"
        
        # Se tem todas as informações
        service = entities.get('service_type') or context.get('service_type')
        date = entities.get('date') or context.get('date')
        time = entities.get('time') or context.get('time')
        
        return f"Perfeito! Vou agendar {service} para {date} às {time}. Preciso de seus dados pessoais para confirmar. Qual seu nome e telefone?"

    def _get_context_updates(self, intent: str, entities: Dict, context: Dict) -> Dict:
        """Retorna atualizações para o contexto da conversa"""
        
        updates = {}
        
        # Atualizar contexto com entidades extraídas
        for key, value in entities.items():
            updates[key] = value
        
        # Atualizar estado da conversa baseado na intenção
        if intent == 'schedule_appointment':
            updates['current_flow'] = 'scheduling'
        elif intent == 'cancel_appointment':
            updates['current_flow'] = 'cancellation'
        
        return updates

