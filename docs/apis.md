# APIs dos Microserviços TimeBox

Esta documentação descreve todas as APIs REST disponíveis nos microserviços do TimeBox.

## Autenticação

Todos os endpoints protegidos requerem um token JWT no header:

```http
Authorization: Bearer <jwt_token>
```

## Códigos de Status HTTP

- `200` - OK
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict
- `422` - Unprocessable Entity
- `500` - Internal Server Error

---

## Users Service (Port 5000)

### POST /api/v1/users/register

Registra um novo usuário.

**Request Body:**
```json
{
    "username": "joao",
    "email": "joao@example.com",
    "password": "senha123",
    "phone": "(11) 99999-9999"
}
```

**Response (201):**
```json
{
    "message": "User created successfully",
    "user": {
        "id": "uuid",
        "username": "joao",
        "email": "joao@example.com",
        "phone": "(11) 99999-9999",
        "role": "user",
        "is_active": true,
        "created_at": "2025-01-09T10:30:00Z"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### POST /api/v1/users/login

Autentica um usuário.

**Request Body:**
```json
{
    "email": "joao@example.com",
    "password": "senha123"
}
```

**Response (200):**
```json
{
    "message": "Login successful",
    "user": {
        "id": "uuid",
        "username": "joao",
        "email": "joao@example.com",
        "role": "user"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### GET /api/v1/users/profile

Obtém o perfil do usuário autenticado.

**Headers:**
```http
Authorization: Bearer <token>
```

**Response (200):**
```json
{
    "user": {
        "id": "uuid",
        "username": "joao",
        "email": "joao@example.com",
        "phone": "(11) 99999-9999",
        "role": "user",
        "is_active": true,
        "created_at": "2025-01-09T10:30:00Z",
        "updated_at": "2025-01-09T10:30:00Z"
    }
}
```

### PUT /api/v1/users/profile

Atualiza o perfil do usuário.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "username": "joao_updated",
    "phone": "(11) 88888-8888"
}
```

**Response (200):**
```json
{
    "message": "Profile updated successfully",
    "user": {
        "id": "uuid",
        "username": "joao_updated",
        "email": "joao@example.com",
        "phone": "(11) 88888-8888",
        "role": "user",
        "is_active": true,
        "updated_at": "2025-01-09T11:00:00Z"
    }
}
```

### POST /api/v1/users/guest

Cria um usuário temporário para agendamento.

**Request Body:**
```json
{
    "username": "Cliente Temporário",
    "phone": "(11) 77777-7777",
    "email": "temp@guest.com"
}
```

**Response (201):**
```json
{
    "message": "Guest user created successfully",
    "user": {
        "id": "uuid",
        "username": "Cliente Temporário",
        "email": "temp@guest.com",
        "phone": "(11) 77777-7777",
        "role": "guest"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## Scheduling Service (Port 5001)

### POST /api/v1/schedules

Cria um novo agendamento.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "service_type": "Corte de Cabelo",
    "date": "2025-01-15",
    "time": "14:00",
    "notes": "Cliente preferencial"
}
```

**Response (201):**
```json
{
    "message": "Schedule created successfully",
    "schedule": {
        "id": "uuid",
        "user_id": "uuid",
        "service_type": "Corte de Cabelo",
        "date": "2025-01-15",
        "time": "14:00",
        "duration_minutes": 60,
        "status": "pending",
        "notes": "Cliente preferencial",
        "created_at": "2025-01-09T10:30:00Z"
    }
}
```

### GET /api/v1/schedules

Lista agendamentos do usuário.

**Headers:**
```http
Authorization: Bearer <token>
```

**Query Parameters:**
- `status` (optional): pending, confirmed, cancelled, completed
- `date_from` (optional): YYYY-MM-DD
- `date_to` (optional): YYYY-MM-DD

**Response (200):**
```json
[
    {
        "id": "uuid",
        "user_id": "uuid",
        "service_type": "Corte de Cabelo",
        "date": "2025-01-15",
        "time": "14:00",
        "duration_minutes": 60,
        "status": "confirmed",
        "notes": "Cliente preferencial",
        "created_at": "2025-01-09T10:30:00Z",
        "updated_at": "2025-01-09T11:00:00Z"
    }
]
```

### GET /api/v1/schedules/{id}

Obtém detalhes de um agendamento específico.

**Headers:**
```http
Authorization: Bearer <token>
```

**Response (200):**
```json
{
    "schedule": {
        "id": "uuid",
        "user_id": "uuid",
        "service_type": "Corte de Cabelo",
        "date": "2025-01-15",
        "time": "14:00",
        "duration_minutes": 60,
        "status": "confirmed",
        "notes": "Cliente preferencial",
        "created_at": "2025-01-09T10:30:00Z",
        "updated_at": "2025-01-09T11:00:00Z"
    }
}
```

### PUT /api/v1/schedules/{id}

Atualiza um agendamento.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "date": "2025-01-16",
    "time": "15:00",
    "notes": "Horário alterado"
}
```

**Response (200):**
```json
{
    "message": "Schedule updated successfully",
    "schedule": {
        "id": "uuid",
        "user_id": "uuid",
        "service_type": "Corte de Cabelo",
        "date": "2025-01-16",
        "time": "15:00",
        "duration_minutes": 60,
        "status": "pending",
        "notes": "Horário alterado",
        "updated_at": "2025-01-09T12:00:00Z"
    }
}
```

### PUT /api/v1/schedules/{id}/cancel

Cancela um agendamento.

**Headers:**
```http
Authorization: Bearer <token>
```

**Response (200):**
```json
{
    "message": "Schedule cancelled successfully",
    "schedule": {
        "id": "uuid",
        "status": "cancelled",
        "updated_at": "2025-01-09T12:30:00Z"
    }
}
```

### GET /api/v1/schedules/available

Verifica horários disponíveis.

**Query Parameters:**
- `date` (required): YYYY-MM-DD
- `service_type` (optional): Nome do tipo de serviço

**Response (200):**
```json
{
    "date": "2025-01-15",
    "available_slots": [
        {
            "time": "09:00",
            "is_available": true,
            "duration_minutes": 60
        },
        {
            "time": "10:00",
            "is_available": false,
            "duration_minutes": 60
        },
        {
            "time": "11:00",
            "is_available": true,
            "duration_minutes": 60
        }
    ]
}
```

### GET /api/v1/service-types

Lista tipos de serviços disponíveis.

**Response (200):**
```json
[
    {
        "id": "uuid",
        "name": "Corte de Cabelo",
        "description": "Corte masculino e feminino",
        "duration_minutes": 60,
        "price": 50.00,
        "is_active": true
    },
    {
        "id": "uuid",
        "name": "Barba",
        "description": "Aparar e modelar barba",
        "duration_minutes": 30,
        "price": 25.00,
        "is_active": true
    }
]
```

---

## Payments Service (Port 5002)

### POST /api/v1/payments/process

Processa um pagamento.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "schedule_id": "uuid",
    "amount": 50.00,
    "currency": "BRL",
    "payment_method": "credit_card",
    "card_details": {
        "number": "4111111111111111",
        "expiry_month": "12",
        "expiry_year": "2026",
        "cvv": "123",
        "holder_name": "João Silva"
    }
}
```

**Response (201):**
```json
{
    "message": "Payment processed successfully",
    "payment": {
        "id": "uuid",
        "user_id": "uuid",
        "schedule_id": "uuid",
        "amount": 50.00,
        "currency": "BRL",
        "status": "completed",
        "gateway_transaction_id": "txn_123456789",
        "payment_method": "credit_card",
        "created_at": "2025-01-09T10:30:00Z"
    }
}
```

### GET /api/v1/payments/history

Lista histórico de pagamentos do usuário.

**Headers:**
```http
Authorization: Bearer <token>
```

**Query Parameters:**
- `status` (optional): pending, completed, failed, refunded
- `date_from` (optional): YYYY-MM-DD
- `date_to` (optional): YYYY-MM-DD

**Response (200):**
```json
[
    {
        "id": "uuid",
        "schedule_id": "uuid",
        "amount": 50.00,
        "currency": "BRL",
        "status": "completed",
        "payment_method": "credit_card",
        "created_at": "2025-01-09T10:30:00Z"
    }
]
```

### GET /api/v1/payments/{id}

Obtém detalhes de um pagamento específico.

**Headers:**
```http
Authorization: Bearer <token>
```

**Response (200):**
```json
{
    "payment": {
        "id": "uuid",
        "user_id": "uuid",
        "schedule_id": "uuid",
        "amount": 50.00,
        "currency": "BRL",
        "status": "completed",
        "gateway_transaction_id": "txn_123456789",
        "payment_method": "credit_card",
        "created_at": "2025-01-09T10:30:00Z",
        "updated_at": "2025-01-09T10:30:00Z"
    }
}
```

### POST /api/v1/payments/{id}/refund

Solicita reembolso de um pagamento.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "reason": "Cancelamento do serviço",
    "amount": 50.00
}
```

**Response (200):**
```json
{
    "message": "Refund processed successfully",
    "payment": {
        "id": "uuid",
        "status": "refunded",
        "refund_amount": 50.00,
        "refund_reason": "Cancelamento do serviço",
        "updated_at": "2025-01-09T12:00:00Z"
    }
}
```

---

## Notifications Service (Port 5003)

### POST /api/v1/notifications/send

Envia uma notificação personalizada.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "user_id": "uuid",
    "type": "email",
    "recipient": "joao@example.com",
    "subject": "Confirmação de Agendamento",
    "message": "Seu agendamento foi confirmado para 15/01/2025 às 14:00."
}
```

**Response (201):**
```json
{
    "message": "Notification sent successfully",
    "notification": {
        "id": "uuid",
        "user_id": "uuid",
        "type": "email",
        "recipient": "joao@example.com",
        "subject": "Confirmação de Agendamento",
        "status": "sent",
        "sent_at": "2025-01-09T10:30:00Z"
    }
}
```

### POST /api/v1/notifications/send-from-template

Envia notificação usando template.

**Headers:**
```http
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "user_id": "uuid",
    "template_name": "schedule_confirmed_email",
    "recipient": "joao@example.com",
    "context": {
        "user_name": "João",
        "service_type": "Corte de Cabelo",
        "date": "15/01/2025",
        "time": "14:00"
    }
}
```

**Response (201):**
```json
{
    "message": "Notification sent from template successfully",
    "notification": {
        "id": "uuid",
        "user_id": "uuid",
        "type": "email",
        "recipient": "joao@example.com",
        "template_name": "schedule_confirmed_email",
        "status": "sent",
        "sent_at": "2025-01-09T10:30:00Z"
    }
}
```

### GET /api/v1/notifications/history

Lista histórico de notificações do usuário.

**Headers:**
```http
Authorization: Bearer <token>
```

**Query Parameters:**
- `type` (optional): email, sms, push
- `status` (optional): pending, sent, delivered, failed

**Response (200):**
```json
[
    {
        "id": "uuid",
        "type": "email",
        "recipient": "joao@example.com",
        "subject": "Confirmação de Agendamento",
        "status": "delivered",
        "sent_at": "2025-01-09T10:30:00Z",
        "delivered_at": "2025-01-09T10:31:00Z"
    }
]
```

### GET /api/v1/notifications/templates

Lista templates de notificação disponíveis.

**Response (200):**
```json
[
    {
        "id": "uuid",
        "name": "schedule_confirmed_email",
        "type": "email",
        "subject_template": "Agendamento Confirmado - {{service_type}}",
        "message_template": "Olá {{user_name}}, seu agendamento de {{service_type}} foi confirmado para {{date}} às {{time}}.",
        "variables": ["user_name", "service_type", "date", "time"]
    }
]
```

---

## Chatbot Service (Port 5004)

### POST /api/v1/chat/message

Processa uma mensagem do chat.

**Request Body:**
```json
{
    "message": "Oi, quero agendar um corte de cabelo para amanhã às 14h",
    "session_id": "uuid",
    "user_id": "uuid"
}
```

**Response (200):**
```json
{
    "message": "Perfeito! Vou agendar corte de cabelo para 2025-01-10 às 14:00. Preciso de seus dados pessoais para confirmar. Qual seu nome e telefone?",
    "session_id": "uuid",
    "intent": "schedule_appointment",
    "confidence": 0.95,
    "entities": {
        "service_type": "Corte de Cabelo",
        "date": "2025-01-10",
        "time": "14:00"
    },
    "action_result": {
        "available_slots": [
            {"time": "14:00", "is_available": true},
            {"time": "15:00", "is_available": true}
        ]
    }
}
```

### GET /api/v1/chat/conversation/{session_id}

Obtém histórico de uma conversa.

**Response (200):**
```json
{
    "conversation": {
        "id": "uuid",
        "session_id": "uuid",
        "user_id": "uuid",
        "status": "active",
        "context": {
            "service_type": "Corte de Cabelo",
            "date": "2025-01-10",
            "current_flow": "scheduling"
        },
        "created_at": "2025-01-09T10:00:00Z",
        "updated_at": "2025-01-09T10:30:00Z"
    },
    "messages": [
        {
            "id": "uuid",
            "sender": "user",
            "message": "Oi, quero agendar um corte de cabelo",
            "intent": "schedule_appointment",
            "confidence": 0.95,
            "timestamp": "2025-01-09T10:00:00Z"
        },
        {
            "id": "uuid",
            "sender": "bot",
            "message": "Olá! Para que data você gostaria agendar?",
            "timestamp": "2025-01-09T10:00:05Z"
        }
    ]
}
```

### GET /api/v1/chat/conversations

Lista conversas do usuário.

**Query Parameters:**
- `user_id` (required): ID do usuário

**Response (200):**
```json
[
    {
        "id": "uuid",
        "session_id": "uuid",
        "user_id": "uuid",
        "status": "completed",
        "created_at": "2025-01-09T10:00:00Z",
        "updated_at": "2025-01-09T10:30:00Z"
    }
]
```

### GET /api/v1/chat/intents

Lista intenções disponíveis (admin).

**Headers:**
```http
Authorization: Bearer <admin_token>
```

**Response (200):**
```json
[
    {
        "id": "uuid",
        "name": "schedule_appointment",
        "description": "Schedule an appointment",
        "patterns": ["agendar", "marcar", "quero marcar"],
        "responses": ["Vou ajudá-lo a agendar"],
        "action": "schedule_appointment",
        "is_active": true
    }
]
```

### POST /api/v1/chat/intents

Cria nova intenção (admin).

**Headers:**
```http
Authorization: Bearer <admin_token>
```

**Request Body:**
```json
{
    "name": "check_hours",
    "description": "Check business hours",
    "patterns": ["horário de funcionamento", "que horas abrem"],
    "responses": ["Funcionamos de segunda a sexta, das 9h às 18h"],
    "action": "get_business_hours"
}
```

**Response (201):**
```json
{
    "message": "Intent created successfully",
    "intent": {
        "id": "uuid",
        "name": "check_hours",
        "description": "Check business hours",
        "patterns": ["horário de funcionamento", "que horas abrem"],
        "responses": ["Funcionamos de segunda a sexta, das 9h às 18h"],
        "action": "get_business_hours",
        "is_active": true,
        "created_at": "2025-01-09T10:30:00Z"
    }
}
```

---

## Códigos de Erro Comuns

### 400 - Bad Request
```json
{
    "message": "Validation error",
    "errors": {
        "email": ["Email is required"],
        "password": ["Password must be at least 6 characters"]
    }
}
```

### 401 - Unauthorized
```json
{
    "message": "Invalid or expired token"
}
```

### 403 - Forbidden
```json
{
    "message": "Insufficient permissions"
}
```

### 404 - Not Found
```json
{
    "message": "Resource not found"
}
```

### 409 - Conflict
```json
{
    "message": "Email already exists"
}
```

### 422 - Unprocessable Entity
```json
{
    "message": "Time slot not available",
    "details": "The selected time is already booked"
}
```

### 500 - Internal Server Error
```json
{
    "message": "Internal server error",
    "error_id": "uuid"
}
```

---

## Rate Limiting

Todos os endpoints têm rate limiting aplicado:

- **API Geral**: 10 requests/segundo por IP
- **Chat**: 5 requests/segundo por IP
- **Burst**: Até 20 requests em rajada para APIs gerais

Headers de resposta incluem:
```http
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 9
X-RateLimit-Reset: 1640995200
```

## Versionamento

Todas as APIs seguem versionamento semântico:
- **v1**: Versão atual estável
- **v2**: Próxima versão (em desenvolvimento)

URLs incluem versão: `/api/v1/endpoint`

