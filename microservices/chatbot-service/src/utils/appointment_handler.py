import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class AppointmentHandler:
    """
    Handler para integração com o microserviço de agendamento.
    Permite ao chatbot criar, consultar e cancelar agendamentos.
    """
    
    def __init__(self):
        self.scheduling_api_url = "http://localhost:5001/api/v1"
        self.users_api_url = "http://localhost:5000/api/v1"
        self.notifications_api_url = "http://localhost:5003/api/v1"
    
    def get_available_slots(self, date: str, service_type: str) -> Dict:
        """
        Consulta horários disponíveis para uma data e tipo de serviço.
        
        Args:
            date (str): Data no formato YYYY-MM-DD
            service_type (str): Tipo de serviço
            
        Returns:
            Dict: Resposta com horários disponíveis
        """
        
        try:
            response = requests.get(
                f"{self.scheduling_api_url}/schedules/available",
                params={
                    'date': date,
                    'service_type': service_type
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'available_slots': data.get('available_slots', []),
                    'message': f"Encontrei {len(data.get('available_slots', []))} horários disponíveis."
                }
            else:
                return {
                    'success': False,
                    'message': 'Não foi possível consultar os horários disponíveis.'
                }
                
        except requests.RequestException as e:
            print(f"Erro ao consultar horários: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de agendamento.'
            }
    
    def create_appointment(self, appointment_data: Dict, user_token: str = None) -> Dict:
        """
        Cria um novo agendamento.
        
        Args:
            appointment_data (Dict): Dados do agendamento
            user_token (str): Token de autenticação do usuário
            
        Returns:
            Dict: Resultado da criação
        """
        
        headers = {'Content-Type': 'application/json'}
        if user_token:
            headers['Authorization'] = f'Bearer {user_token}'
        
        try:
            response = requests.post(
                f"{self.scheduling_api_url}/schedules",
                json=appointment_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 201:
                data = response.json()
                schedule = data.get('schedule', {})
                
                # Enviar notificação de confirmação
                self._send_confirmation_notification(schedule)
                
                return {
                    'success': True,
                    'schedule': schedule,
                    'message': f"Agendamento criado com sucesso! ID: {schedule.get('id', 'N/A')}"
                }
            else:
                error_data = response.json()
                return {
                    'success': False,
                    'message': error_data.get('message', 'Erro ao criar agendamento.')
                }
                
        except requests.RequestException as e:
            print(f"Erro ao criar agendamento: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de agendamento.'
            }
    
    def get_user_appointments(self, user_token: str) -> Dict:
        """
        Consulta agendamentos do usuário.
        
        Args:
            user_token (str): Token de autenticação do usuário
            
        Returns:
            Dict: Lista de agendamentos
        """
        
        headers = {'Authorization': f'Bearer {user_token}'}
        
        try:
            response = requests.get(
                f"{self.scheduling_api_url}/schedules",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                schedules = response.json()
                return {
                    'success': True,
                    'schedules': schedules,
                    'message': f"Você tem {len(schedules)} agendamento(s)."
                }
            else:
                return {
                    'success': False,
                    'message': 'Não foi possível consultar seus agendamentos.'
                }
                
        except requests.RequestException as e:
            print(f"Erro ao consultar agendamentos: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de agendamento.'
            }
    
    def cancel_appointment(self, schedule_id: str, user_token: str) -> Dict:
        """
        Cancela um agendamento.
        
        Args:
            schedule_id (str): ID do agendamento
            user_token (str): Token de autenticação do usuário
            
        Returns:
            Dict: Resultado do cancelamento
        """
        
        headers = {'Authorization': f'Bearer {user_token}'}
        
        try:
            response = requests.put(
                f"{self.scheduling_api_url}/schedules/{schedule_id}/cancel",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                schedule = data.get('schedule', {})
                
                # Enviar notificação de cancelamento
                self._send_cancellation_notification(schedule)
                
                return {
                    'success': True,
                    'schedule': schedule,
                    'message': 'Agendamento cancelado com sucesso!'
                }
            else:
                error_data = response.json()
                return {
                    'success': False,
                    'message': error_data.get('message', 'Erro ao cancelar agendamento.')
                }
                
        except requests.RequestException as e:
            print(f"Erro ao cancelar agendamento: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de agendamento.'
            }
    
    def get_service_types(self) -> Dict:
        """
        Consulta tipos de serviços disponíveis.
        
        Returns:
            Dict: Lista de tipos de serviços
        """
        
        try:
            response = requests.get(
                f"{self.scheduling_api_url}/service-types",
                timeout=10
            )
            
            if response.status_code == 200:
                services = response.json()
                return {
                    'success': True,
                    'services': services,
                    'message': f"Temos {len(services)} tipos de serviços disponíveis."
                }
            else:
                return {
                    'success': False,
                    'message': 'Não foi possível consultar os serviços disponíveis.'
                }
                
        except requests.RequestException as e:
            print(f"Erro ao consultar serviços: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de agendamento.'
            }
    
    def find_user_by_phone(self, phone: str) -> Dict:
        """
        Busca usuário pelo telefone.
        
        Args:
            phone (str): Número de telefone
            
        Returns:
            Dict: Dados do usuário se encontrado
        """
        
        try:
            response = requests.get(
                f"{self.users_api_url}/users",
                params={'phone': phone},
                timeout=10
            )
            
            if response.status_code == 200:
                users = response.json()
                if users:
                    return {
                        'success': True,
                        'user': users[0],
                        'message': 'Usuário encontrado!'
                    }
                else:
                    return {
                        'success': False,
                        'message': 'Usuário não encontrado com este telefone.'
                    }
            else:
                return {
                    'success': False,
                    'message': 'Erro ao buscar usuário.'
                }
                
        except requests.RequestException as e:
            print(f"Erro ao buscar usuário: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de usuários.'
            }
    
    def create_guest_user(self, user_data: Dict) -> Dict:
        """
        Cria um usuário temporário para agendamento.
        
        Args:
            user_data (Dict): Dados do usuário
            
        Returns:
            Dict: Resultado da criação
        """
        
        try:
            response = requests.post(
                f"{self.users_api_url}/users/guest",
                json=user_data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 201:
                data = response.json()
                return {
                    'success': True,
                    'user': data.get('user', {}),
                    'token': data.get('token', ''),
                    'message': 'Usuário criado com sucesso!'
                }
            else:
                error_data = response.json()
                return {
                    'success': False,
                    'message': error_data.get('message', 'Erro ao criar usuário.')
                }
                
        except requests.RequestException as e:
            print(f"Erro ao criar usuário: {e}")
            return {
                'success': False,
                'message': 'Erro de conexão com o serviço de usuários.'
            }
    
    def _send_confirmation_notification(self, schedule: Dict):
        """Envia notificação de confirmação de agendamento"""
        
        try:
            notification_data = {
                'user_id': schedule.get('user_id'),
                'template_name': 'schedule_created_sms',
                'recipient': schedule.get('user_phone', ''),
                'context': {
                    'user_name': schedule.get('user_name', 'Cliente'),
                    'service_type': schedule.get('service_type'),
                    'date': schedule.get('date'),
                    'time': schedule.get('time'),
                    'status': schedule.get('status')
                }
            }
            
            requests.post(
                f"{self.notifications_api_url}/notifications/send-from-template",
                json=notification_data,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
        except Exception as e:
            print(f"Erro ao enviar notificação de confirmação: {e}")
    
    def _send_cancellation_notification(self, schedule: Dict):
        """Envia notificação de cancelamento de agendamento"""
        
        try:
            notification_data = {
                'user_id': schedule.get('user_id'),
                'template_name': 'schedule_cancelled_sms',
                'recipient': schedule.get('user_phone', ''),
                'context': {
                    'user_name': schedule.get('user_name', 'Cliente'),
                    'service_type': schedule.get('service_type'),
                    'date': schedule.get('date'),
                    'time': schedule.get('time')
                }
            }
            
            requests.post(
                f"{self.notifications_api_url}/notifications/send-from-template",
                json=notification_data,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
        except Exception as e:
            print(f"Erro ao enviar notificação de cancelamento: {e}")
    
    def format_available_slots_message(self, slots: List[Dict]) -> str:
        """
        Formata lista de horários disponíveis em mensagem amigável.
        
        Args:
            slots (List[Dict]): Lista de horários disponíveis
            
        Returns:
            str: Mensagem formatada
        """
        
        if not slots:
            return "Não há horários disponíveis para esta data."
        
        available_times = [slot['time'] for slot in slots if slot.get('is_available')]
        
        if not available_times:
            return "Não há horários disponíveis para esta data."
        
        if len(available_times) <= 5:
            times_str = ", ".join(available_times)
            return f"Horários disponíveis: {times_str}. Qual horário você prefere?"
        else:
            first_times = ", ".join(available_times[:5])
            return f"Alguns horários disponíveis: {first_times} e mais {len(available_times) - 5} opções. Qual horário você prefere?"
    
    def format_appointments_message(self, schedules: List[Dict]) -> str:
        """
        Formata lista de agendamentos em mensagem amigável.
        
        Args:
            schedules (List[Dict]): Lista de agendamentos
            
        Returns:
            str: Mensagem formatada
        """
        
        if not schedules:
            return "Você não tem agendamentos."
        
        active_schedules = [s for s in schedules if s.get('status') in ['pending', 'confirmed']]
        
        if not active_schedules:
            return "Você não tem agendamentos ativos."
        
        message = "Seus agendamentos:\n"
        for i, schedule in enumerate(active_schedules[:3], 1):
            message += f"{i}. {schedule.get('service_type')} - {schedule.get('date')} às {schedule.get('time')}\n"
        
        if len(active_schedules) > 3:
            message += f"... e mais {len(active_schedules) - 3} agendamento(s)."
        
        return message

