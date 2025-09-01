import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useAuth } from '../contexts/AuthContext';
import { 
  Calendar, 
  Clock, 
  CreditCard, 
  Bell, 
  Users, 
  Shield,
  Smartphone,
  CheckCircle
} from 'lucide-react';

const Home = () => {
  const { isAuthenticated } = useAuth();

  const features = [
    {
      icon: Calendar,
      title: 'Agendamento Inteligente',
      description: 'Sistema completo de agendamento com verificação de disponibilidade em tempo real.'
    },
    {
      icon: CreditCard,
      title: 'Pagamentos Seguros',
      description: 'Processamento seguro de pagamentos com múltiplas formas de pagamento.'
    },
    {
      icon: Bell,
      title: 'Notificações Automáticas',
      description: 'Receba lembretes por email e SMS sobre seus agendamentos.'
    },
    {
      icon: Users,
      title: 'Gestão de Clientes',
      description: 'Gerencie seus clientes e histórico de atendimentos de forma eficiente.'
    },
    {
      icon: Shield,
      title: 'Segurança Avançada',
      description: 'Autenticação JWT e criptografia de dados para máxima segurança.'
    },
    {
      icon: Smartphone,
      title: 'Chatbot Integrado',
      description: 'Agendamento automático através de chatbot inteligente.'
    }
  ];

  const stats = [
    { label: 'Agendamentos Realizados', value: '10,000+' },
    { label: 'Clientes Satisfeitos', value: '2,500+' },
    { label: 'Empresas Atendidas', value: '150+' },
    { label: 'Uptime', value: '99.9%' }
  ];

  return (
    <div className="space-y-16">
      {/* Hero Section */}
      <section className="text-center space-y-8">
        <div className="space-y-4">
          <h1 className="text-4xl md:text-6xl font-bold text-gray-900">
            Simplifique seus
            <span className="text-blue-600"> Agendamentos</span>
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Plataforma completa de agendamento em microserviços. Gerencie horários, 
            pagamentos e notificações de forma integrada e eficiente.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          {isAuthenticated ? (
            <Button size="lg" asChild>
              <Link to="/schedules">
                <Calendar className="mr-2 h-5 w-5" />
                Meus Agendamentos
              </Link>
            </Button>
          ) : (
            <>
              <Button size="lg" asChild>
                <Link to="/register">
                  Começar Agora
                </Link>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <Link to="/login">
                  Fazer Login
                </Link>
              </Button>
            </>
          )}
        </div>
      </section>

      {/* Stats Section */}
      <section className="grid grid-cols-2 md:grid-cols-4 gap-8">
        {stats.map((stat, index) => (
          <div key={index} className="text-center">
            <div className="text-3xl md:text-4xl font-bold text-blue-600 mb-2">
              {stat.value}
            </div>
            <div className="text-gray-600">{stat.label}</div>
          </div>
        ))}
      </section>

      {/* Features Section */}
      <section className="space-y-12">
        <div className="text-center space-y-4">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900">
            Recursos Avançados
          </h2>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Uma plataforma completa com tudo que você precisa para gerenciar 
            seus agendamentos de forma profissional.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card key={index} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-center space-x-3">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <Icon className="h-6 w-6 text-blue-600" />
                    </div>
                    <CardTitle className="text-lg">{feature.title}</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </section>

      {/* Architecture Section */}
      <section className="bg-gray-100 -mx-4 sm:-mx-6 lg:-mx-8 px-4 sm:px-6 lg:px-8 py-16 rounded-lg">
        <div className="text-center space-y-8">
          <div className="space-y-4">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900">
              Arquitetura em Microserviços
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Construído com tecnologias modernas para garantir escalabilidade, 
              confiabilidade e performance.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { name: 'Usuários', description: 'Autenticação JWT' },
              { name: 'Agendamento', description: 'Gestão de horários' },
              { name: 'Pagamentos', description: 'Gateway integrado' },
              { name: 'Notificações', description: 'Email e SMS' }
            ].map((service, index) => (
              <Card key={index} className="bg-white">
                <CardHeader className="text-center">
                  <CardTitle className="text-lg">{service.name}</CardTitle>
                  <CardDescription>{service.description}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>

          <div className="flex flex-wrap justify-center gap-4 text-sm text-gray-600">
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span>Kubernetes</span>
            </div>
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span>CI/CD GitLab</span>
            </div>
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span>Docker</span>
            </div>
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span>React</span>
            </div>
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span>Flask</span>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      {!isAuthenticated && (
        <section className="text-center space-y-8 bg-blue-600 text-white -mx-4 sm:-mx-6 lg:-mx-8 px-4 sm:px-6 lg:px-8 py-16 rounded-lg">
          <div className="space-y-4">
            <h2 className="text-3xl md:text-4xl font-bold">
              Pronto para começar?
            </h2>
            <p className="text-xl opacity-90 max-w-2xl mx-auto">
              Junte-se a milhares de empresas que já confiam no TimeBox 
              para gerenciar seus agendamentos.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" variant="secondary" asChild>
              <Link to="/register">
                Criar Conta Gratuita
              </Link>
            </Button>
            <Button size="lg" variant="outline" className="border-white text-white hover:bg-white hover:text-blue-600" asChild>
              <Link to="/login">
                Já tenho conta
              </Link>
            </Button>
          </div>
        </section>
      )}
    </div>
  );
};

export default Home;

