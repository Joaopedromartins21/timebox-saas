# Arquitetura do Sistema TimeBox

## Visão Geral

O TimeBox é construído seguindo os princípios de arquitetura de microserviços, proporcionando escalabilidade, manutenibilidade e flexibilidade. Cada serviço é independente, com sua própria base de dados e responsabilidades bem definidas.

## Diagrama de Arquitetura

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Load Balancer │    │   API Gateway   │
│   (React)       │◄──►│   (Nginx)       │◄──►│   (Nginx)       │
│   Port: 3000    │    │   Port: 80      │    │   Port: 80      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                       ┌────────────────────────────────┼────────────────────────────────┐
                       │                                │                                │
                       ▼                                ▼                                ▼
            ┌─────────────────┐              ┌─────────────────┐              ┌─────────────────┐
            │ Users Service   │              │Scheduling Service│             │ Payments Service│
            │ Port: 5000      │              │ Port: 5001      │              │ Port: 5002      │
            │ - Authentication│              │ - Appointments  │              │ - Transactions  │
            │ - User Management│             │ - Availability  │              │ - Payment Gateway│
            │ - JWT Tokens    │              │ - Service Types │              │ - Billing       │
            └─────────────────┘              └─────────────────┘              └─────────────────┘
                       │                                │                                │
                       ▼                                ▼                                ▼
            ┌─────────────────┐              ┌─────────────────┐              ┌─────────────────┐
            │   SQLite DB     │              │   SQLite DB     │              │   SQLite DB     │
            │   users.db      │              │ scheduling.db   │              │  payments.db    │
            └─────────────────┘              └─────────────────┘              └─────────────────┘

                       ┌─────────────────┐              ┌─────────────────┐
                       │Notifications    │              │ Chatbot Service │
                       │Service          │              │ Port: 5004      │
                       │Port: 5003       │              │ - NLP Processing│
                       │- Email/SMS      │◄─────────────┤ - Intent Detection│
                       │- Templates      │              │ - Auto Scheduling│
                       │- Delivery Status│              │ - OpenAI Integration│
                       └─────────────────┘              └─────────────────┘
                                │                                │
                                ▼                                ▼
                       ┌─────────────────┐              ┌─────────────────┐
                       │   SQLite DB     │              │   SQLite DB     │
                       │notifications.db │              │   chatbot.db    │
                       └─────────────────┘              └─────────────────┘
```

## Componentes Principais

### 1. Frontend (React)

**Responsabilidades:**
- Interface do usuário
- Autenticação de usuários
- Gestão de agendamentos
- Interface do chatbot
- Dashboard administrativo

**Tecnologias:**
- React 18 com Vite
- Tailwind CSS
- shadcn/ui
- React Router
- Axios para HTTP

**Comunicação:**
- REST APIs com os microserviços
- WebSocket para chat em tempo real

### 2. API Gateway (Nginx)

**Responsabilidades:**
- Roteamento de requisições
- Load balancing
- Rate limiting
- SSL termination
- Compressão GZIP

**Configuração:**
- Proxy reverso para microserviços
- Headers de segurança
- Cache de assets estáticos
- Health checks

### 3. Users Service

**Responsabilidades:**
- Autenticação e autorização
- Gerenciamento de usuários
- Geração de tokens JWT
- Perfis de usuário
- Controle de acesso

**Endpoints Principais:**
```
POST /api/v1/users/register
POST /api/v1/users/login
GET  /api/v1/users/profile
PUT  /api/v1/users/profile
POST /api/v1/users/guest
```

**Modelo de Dados:**
```python
User {
    id: UUID
    username: String
    email: String
    password_hash: String
    phone: String
    role: Enum(admin, user, guest)
    is_active: Boolean
    created_at: DateTime
    updated_at: DateTime
}
```

### 4. Scheduling Service

**Responsabilidades:**
- Gestão de agendamentos
- Verificação de disponibilidade
- Tipos de serviços
- Horários de funcionamento
- Conflitos de agenda

**Endpoints Principais:**
```
POST /api/v1/schedules
GET  /api/v1/schedules
PUT  /api/v1/schedules/{id}
DELETE /api/v1/schedules/{id}
GET  /api/v1/schedules/available
GET  /api/v1/service-types
```

**Modelo de Dados:**
```python
Schedule {
    id: UUID
    user_id: UUID
    service_type: String
    date: Date
    time: Time
    duration_minutes: Integer
    status: Enum(pending, confirmed, cancelled, completed)
    notes: Text
    created_at: DateTime
    updated_at: DateTime
}

ServiceType {
    id: UUID
    name: String
    description: Text
    duration_minutes: Integer
    price: Decimal
    is_active: Boolean
}
```

### 5. Payments Service

**Responsabilidades:**
- Processamento de pagamentos
- Gateway de pagamento simulado
- Histórico de transações
- Faturamento
- Relatórios financeiros

**Endpoints Principais:**
```
POST /api/v1/payments/process
GET  /api/v1/payments/history
GET  /api/v1/payments/{id}
POST /api/v1/payments/refund
```

**Modelo de Dados:**
```python
Payment {
    id: UUID
    user_id: UUID
    schedule_id: UUID
    amount: Decimal
    currency: String
    status: Enum(pending, completed, failed, refunded)
    gateway_transaction_id: String
    payment_method: String
    created_at: DateTime
    updated_at: DateTime
}
```

### 6. Notifications Service

**Responsabilidades:**
- Envio de emails e SMS
- Templates de notificação
- Status de entrega
- Agendamento de notificações
- Logs de comunicação

**Endpoints Principais:**
```
POST /api/v1/notifications/send
POST /api/v1/notifications/send-from-template
GET  /api/v1/notifications/history
GET  /api/v1/notifications/templates
```

**Modelo de Dados:**
```python
Notification {
    id: UUID
    user_id: UUID
    type: Enum(email, sms, push)
    recipient: String
    subject: String
    message: Text
    status: Enum(pending, sent, delivered, failed)
    sent_at: DateTime
    delivered_at: DateTime
}

NotificationTemplate {
    id: UUID
    name: String
    type: Enum(email, sms)
    subject_template: String
    message_template: String
    variables: JSON
}
```

### 7. Chatbot Service

**Responsabilidades:**
- Processamento de linguagem natural
- Detecção de intenções
- Extração de entidades
- Agendamento automático
- Integração com OpenAI GPT

**Endpoints Principais:**
```
POST /api/v1/chat/message
GET  /api/v1/chat/conversation/{session_id}
GET  /api/v1/chat/conversations
POST /api/v1/chat/intents
```

**Modelo de Dados:**
```python
Conversation {
    id: UUID
    user_id: UUID (optional)
    session_id: UUID
    status: Enum(active, completed, abandoned)
    context: JSON
    created_at: DateTime
    updated_at: DateTime
}

Message {
    id: UUID
    conversation_id: UUID
    sender: Enum(user, bot)
    message: Text
    intent: String
    entities: JSON
    confidence: Float
    timestamp: DateTime
}

Intent {
    id: UUID
    name: String
    description: Text
    patterns: JSON
    responses: JSON
    action: String
    is_active: Boolean
}
```

## Padrões de Comunicação

### 1. Comunicação Síncrona

**REST APIs:**
- HTTP/HTTPS para comunicação entre frontend e backend
- JSON como formato de dados
- Status codes HTTP padronizados
- Autenticação via JWT Bearer tokens

**Exemplo de Requisição:**
```http
POST /api/v1/schedules
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
    "service_type": "Corte de Cabelo",
    "date": "2025-01-10",
    "time": "14:00",
    "notes": "Cliente preferencial"
}
```

### 2. Comunicação Assíncrona

**Event-Driven (Futuro):**
- Message queues para eventos
- Pub/Sub para notificações
- Event sourcing para auditoria

### 3. Inter-Service Communication

**Service-to-Service:**
- HTTP REST entre microserviços
- Circuit breaker pattern
- Retry policies
- Timeout configurations

## Segurança

### 1. Autenticação e Autorização

**JWT (JSON Web Tokens):**
```python
{
    "user_id": "uuid",
    "username": "joao",
    "role": "user",
    "exp": 1640995200,
    "iat": 1640908800
}
```

**Roles e Permissões:**
- `admin`: Acesso total ao sistema
- `user`: Acesso a funcionalidades de usuário
- `guest`: Acesso limitado para agendamentos

### 2. Segurança de Rede

**Headers de Segurança:**
```nginx
add_header X-Frame-Options DENY;
add_header X-Content-Type-Options nosniff;
add_header X-XSS-Protection "1; mode=block";
```

**Rate Limiting:**
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=chat:10m rate=5r/s;
```

### 3. Secrets Management

**Kubernetes Secrets:**
- OpenAI API keys
- JWT secret keys
- Database credentials
- Third-party API keys

## Escalabilidade

### 1. Horizontal Scaling

**Kubernetes Deployments:**
- Múltiplas réplicas por serviço
- Auto-scaling baseado em CPU/memória
- Load balancing automático

### 2. Database Scaling

**Estratégias:**
- Read replicas para consultas
- Sharding por tenant
- Cache Redis para sessões
- CDN para assets estáticos

### 3. Performance

**Otimizações:**
- Compressão GZIP
- Cache de assets
- Lazy loading no frontend
- Connection pooling
- Query optimization

## Monitoramento e Observabilidade

### 1. Health Checks

**Kubernetes Probes:**
```yaml
livenessProbe:
  httpGet:
    path: /api/v1/health
    port: 5000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /api/v1/health
    port: 5000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### 2. Logging

**Structured Logging:**
```python
{
    "timestamp": "2025-01-09T10:30:00Z",
    "level": "INFO",
    "service": "users-service",
    "message": "User authenticated successfully",
    "user_id": "uuid",
    "request_id": "uuid"
}
```

### 3. Métricas

**Prometheus Metrics:**
- Request rate
- Response time
- Error rate
- Resource utilization

## Disaster Recovery

### 1. Backup Strategy

**Database Backups:**
- Daily automated backups
- Point-in-time recovery
- Cross-region replication

### 2. High Availability

**Multi-AZ Deployment:**
- Kubernetes cluster em múltiplas zonas
- Load balancer com health checks
- Failover automático

## Evolução da Arquitetura

### 1. Próximos Passos

**Melhorias Planejadas:**
- Message queues (RabbitMQ/Apache Kafka)
- Cache distribuído (Redis)
- Database PostgreSQL
- Monitoring (Prometheus + Grafana)
- Service mesh (Istio)

### 2. Migração Gradual

**Estratégia:**
- Strangler Fig pattern
- Feature flags
- Blue-green deployments
- Canary releases

