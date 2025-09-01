# TimeBox - Plataforma SaaS de Agendamento

Uma plataforma completa de agendamento desenvolvida em arquitetura de microserviços, com deploy orquestrado no Kubernetes, CI/CD com GitLab e chatbot integrado para agendamento automático.

## 🚀 Visão Geral

TimeBox é uma solução SaaS moderna para gerenciamento de agendamentos, construída com as melhores práticas de desenvolvimento e arquitetura de software. A plataforma oferece uma experiência completa para empresas que precisam gerenciar horários, pagamentos e notificações de forma integrada e eficiente.

### ✨ Principais Características

- **Arquitetura em Microserviços**: Sistema modular e escalável
- **Interface Moderna**: Frontend React com design responsivo
- **Chatbot Inteligente**: Agendamento automático com IA
- **Pagamentos Seguros**: Gateway de pagamento integrado
- **Notificações Automáticas**: Email e SMS para lembretes
- **Deploy Kubernetes**: Orquestração containerizada
- **CI/CD GitLab**: Pipeline automatizado de deploy

## 🏗️ Arquitetura

### Microserviços

1. **Users Service** (Porta 5000)
   - Autenticação JWT
   - Gerenciamento de usuários
   - Controle de acesso

2. **Scheduling Service** (Porta 5001)
   - Gestão de agendamentos
   - Verificação de disponibilidade
   - Tipos de serviços

3. **Payments Service** (Porta 5002)
   - Processamento de pagamentos
   - Gateway simulado
   - Histórico de transações

4. **Notifications Service** (Porta 5003)
   - Envio de emails e SMS
   - Templates de notificação
   - Status de entrega

5. **Chatbot Service** (Porta 5004)
   - Processamento de linguagem natural
   - Agendamento automático
   - Integração com OpenAI GPT

### Frontend

- **React 18** com Vite
- **Tailwind CSS** para estilização
- **shadcn/ui** para componentes
- **React Router** para navegação
- **Axios** para requisições HTTP

## 🛠️ Tecnologias Utilizadas

### Backend
- **Python 3.11** - Linguagem principal
- **Flask** - Framework web
- **SQLAlchemy** - ORM
- **SQLite** - Banco de dados
- **JWT** - Autenticação
- **OpenAI API** - Processamento de linguagem natural

### Frontend
- **React 18** - Framework frontend
- **TypeScript/JavaScript** - Linguagem
- **Tailwind CSS** - Framework CSS
- **Vite** - Build tool
- **shadcn/ui** - Biblioteca de componentes

### DevOps
- **Docker** - Containerização
- **Kubernetes** - Orquestração
- **GitLab CI/CD** - Pipeline de deploy
- **Nginx** - Load balancer e proxy reverso

## 📦 Estrutura do Projeto

```
timebox-saas/
├── microservices/
│   ├── users-service/
│   ├── scheduling-service/
│   ├── payments-service/
│   ├── notifications-service/
│   └── chatbot-service/
├── frontend/
├── infrastructure/
│   ├── kubernetes/
│   ├── nginx/
│   └── gitlab-ci/
├── scripts/
├── docs/
└── docker-compose.yml
```

## 🚀 Como Executar

### Pré-requisitos

- Docker e Docker Compose
- Node.js 20+
- Python 3.11+
- Kubernetes (opcional)

### Desenvolvimento Local

1. **Clone o repositório**
```bash
git clone https://github.com/Joaopedromartins21/timebox-saas.git
cd timebox-saas
```

2. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Execute com Docker Compose**
```bash
docker-compose up -d
```

4. **Acesse a aplicação**
- Frontend: http://localhost:3000
- API Gateway: http://localhost:80

### Deploy no Kubernetes

1. **Configure o cluster Kubernetes**
```bash
kubectl config current-context
```

2. **Execute o script de deploy**
```bash
./scripts/deploy.sh
```

3. **Acesse via port-forward**
```bash
kubectl port-forward service/nginx 8080:80 -n timebox
```

## 🔧 Configuração

### Variáveis de Ambiente

```env
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_API_BASE=https://api.openai.com/v1

# Database
DATABASE_URL=sqlite:///src/database/app.db

# JWT
JWT_SECRET_KEY=your-jwt-secret-key

# Flask
FLASK_ENV=development
```

### Credenciais de Demonstração

- **Admin**: admin@timebox.com / admin123
- **Cliente**: cliente@timebox.com / cliente123

## 📚 Documentação

- [Arquitetura do Sistema](docs/architecture.md)
- [APIs dos Microserviços](docs/apis.md)
- [Deploy no Kubernetes](docs/kubernetes.md)
- [Pipeline CI/CD](docs/gitlab-ci.md)
- [Chatbot](docs/chatbot.md)

## 🧪 Testes

### Executar Testes Unitários

```bash
# Backend
cd microservices/users-service
python -m pytest tests/

# Frontend
cd frontend
npm test
```

### Testes de Integração

```bash
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 🤖 Chatbot

O chatbot utiliza OpenAI GPT para processamento de linguagem natural e pode:

- Detectar intenções de agendamento
- Extrair entidades (data, hora, serviço)
- Verificar disponibilidade
- Criar agendamentos automaticamente
- Enviar notificações de confirmação

### Exemplo de Conversa

```
Usuário: "Oi, quero agendar um corte de cabelo para amanhã às 14h"
Bot: "Perfeito! Vou agendar corte de cabelo para [data] às 14:00. 
      Preciso de seus dados pessoais para confirmar. Qual seu nome e telefone?"
```

## 🔒 Segurança

- Autenticação JWT
- Rate limiting no Nginx
- Headers de segurança
- Validação de entrada
- Secrets no Kubernetes

## 📈 Monitoramento

- Health checks em todos os serviços
- Logs centralizados
- Métricas de performance
- Alertas de disponibilidade

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 👨‍💻 Autor

**João Pedro Martins**
- GitHub: [@Joaopedromartins21](https://github.com/Joaopedromartins21)
- LinkedIn: [João Pedro Martins](https://linkedin.com/in/joaopedromartins21)

## 🙏 Agradecimentos

- OpenAI pela API GPT
- Comunidade React e Flask
- Kubernetes e Docker
- Todos os contribuidores open source

---

⭐ Se este projeto foi útil para você, considere dar uma estrela!

