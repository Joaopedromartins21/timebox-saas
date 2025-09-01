import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { scheduling } from '../lib/api';
import { format, addDays } from 'date-fns';
import { ptBR } from 'date-fns/locale';
import { 
  Calendar, 
  Clock, 
  Plus, 
  AlertCircle, 
  CheckCircle, 
  X,
  RefreshCw
} from 'lucide-react';

const Schedules = () => {
  const [schedules, setSchedules] = useState([]);
  const [serviceTypes, setServiceTypes] = useState([]);
  const [availableSlots, setAvailableSlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [loadingSlots, setLoadingSlots] = useState(false);

  const [newSchedule, setNewSchedule] = useState({
    date: format(new Date(), 'yyyy-MM-dd'),
    time: '',
    service_type: '',
    notes: ''
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [schedulesRes, serviceTypesRes] = await Promise.all([
        scheduling.getSchedules(),
        scheduling.getServiceTypes()
      ]);
      
      setSchedules(schedulesRes.data);
      setServiceTypes(serviceTypesRes.data);
    } catch (err) {
      setError('Erro ao carregar dados');
    } finally {
      setLoading(false);
    }
  };

  const loadAvailableSlots = async (date, serviceType) => {
    if (!date || !serviceType) return;
    
    try {
      setLoadingSlots(true);
      const response = await scheduling.getAvailableSlots(date, serviceType);
      setAvailableSlots(response.data.available_slots || []);
    } catch (err) {
      setError('Erro ao carregar horários disponíveis');
      setAvailableSlots([]);
    } finally {
      setLoadingSlots(false);
    }
  };

  const handleScheduleChange = (field, value) => {
    setNewSchedule(prev => ({
      ...prev,
      [field]: value
    }));

    // Load available slots when date or service type changes
    if (field === 'date' || field === 'service_type') {
      const date = field === 'date' ? value : newSchedule.date;
      const serviceType = field === 'service_type' ? value : newSchedule.service_type;
      
      if (date && serviceType) {
        loadAvailableSlots(date, serviceType);
      }
    }
  };

  const handleCreateSchedule = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      await scheduling.createSchedule(newSchedule);
      setSuccess('Agendamento criado com sucesso!');
      setIsDialogOpen(false);
      setNewSchedule({
        date: format(new Date(), 'yyyy-MM-dd'),
        time: '',
        service_type: '',
        notes: ''
      });
      setAvailableSlots([]);
      loadData();
    } catch (err) {
      setError(err.response?.data?.message || 'Erro ao criar agendamento');
    }
  };

  const handleCancelSchedule = async (scheduleId) => {
    if (!confirm('Tem certeza que deseja cancelar este agendamento?')) {
      return;
    }

    try {
      await scheduling.cancelSchedule(scheduleId);
      setSuccess('Agendamento cancelado com sucesso!');
      loadData();
    } catch (err) {
      setError(err.response?.data?.message || 'Erro ao cancelar agendamento');
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      pending: { label: 'Pendente', variant: 'secondary' },
      confirmed: { label: 'Confirmado', variant: 'default' },
      cancelled: { label: 'Cancelado', variant: 'destructive' },
      completed: { label: 'Concluído', variant: 'success' }
    };

    const config = statusConfig[status] || statusConfig.pending;
    return (
      <Badge variant={config.variant}>
        {config.label}
      </Badge>
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Meus Agendamentos</h1>
          <p className="text-gray-600">Gerencie seus agendamentos e crie novos</p>
        </div>
        
        <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="mr-2 h-4 w-4" />
              Novo Agendamento
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-md">
            <DialogHeader>
              <DialogTitle>Criar Novo Agendamento</DialogTitle>
              <DialogDescription>
                Selecione o serviço, data e horário desejado
              </DialogDescription>
            </DialogHeader>
            
            <form onSubmit={handleCreateSchedule} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="service_type">Tipo de Serviço</Label>
                <Select 
                  value={newSchedule.service_type} 
                  onValueChange={(value) => handleScheduleChange('service_type', value)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione um serviço" />
                  </SelectTrigger>
                  <SelectContent>
                    {serviceTypes.map((service) => (
                      <SelectItem key={service.id} value={service.name}>
                        {service.name} - R$ {service.price.toFixed(2)} ({service.duration_minutes}min)
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="date">Data</Label>
                <Input
                  id="date"
                  type="date"
                  value={newSchedule.date}
                  min={format(new Date(), 'yyyy-MM-dd')}
                  max={format(addDays(new Date(), 30), 'yyyy-MM-dd')}
                  onChange={(e) => handleScheduleChange('date', e.target.value)}
                  required
                />
              </div>

              {availableSlots.length > 0 && (
                <div className="space-y-2">
                  <Label>Horários Disponíveis</Label>
                  <div className="grid grid-cols-3 gap-2 max-h-32 overflow-y-auto">
                    {availableSlots.map((slot) => (
                      <Button
                        key={slot.time}
                        type="button"
                        variant={newSchedule.time === slot.time ? "default" : "outline"}
                        size="sm"
                        disabled={!slot.is_available}
                        onClick={() => handleScheduleChange('time', slot.time)}
                        className="text-xs"
                      >
                        {slot.time}
                      </Button>
                    ))}
                  </div>
                </div>
              )}

              {loadingSlots && (
                <div className="flex items-center justify-center py-4">
                  <RefreshCw className="h-4 w-4 animate-spin mr-2" />
                  <span className="text-sm text-gray-600">Carregando horários...</span>
                </div>
              )}

              <div className="space-y-2">
                <Label htmlFor="notes">Observações (opcional)</Label>
                <Input
                  id="notes"
                  placeholder="Alguma observação especial..."
                  value={newSchedule.notes}
                  onChange={(e) => handleScheduleChange('notes', e.target.value)}
                />
              </div>

              <Button 
                type="submit" 
                className="w-full"
                disabled={!newSchedule.service_type || !newSchedule.date || !newSchedule.time}
              >
                Criar Agendamento
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Alerts */}
      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {success && (
        <Alert className="border-green-200 bg-green-50">
          <CheckCircle className="h-4 w-4 text-green-600" />
          <AlertDescription className="text-green-800">{success}</AlertDescription>
        </Alert>
      )}

      {/* Schedules List */}
      <div className="grid gap-4">
        {schedules.length === 0 ? (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-12">
              <Calendar className="h-12 w-12 text-gray-400 mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Nenhum agendamento encontrado
              </h3>
              <p className="text-gray-600 text-center mb-4">
                Você ainda não possui agendamentos. Crie seu primeiro agendamento agora!
              </p>
              <Button onClick={() => setIsDialogOpen(true)}>
                <Plus className="mr-2 h-4 w-4" />
                Criar Agendamento
              </Button>
            </CardContent>
          </Card>
        ) : (
          schedules.map((schedule) => (
            <Card key={schedule.id}>
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div>
                    <CardTitle className="flex items-center space-x-2">
                      <span>{schedule.service_type}</span>
                      {getStatusBadge(schedule.status)}
                    </CardTitle>
                    <CardDescription className="flex items-center space-x-4 mt-2">
                      <div className="flex items-center space-x-1">
                        <Calendar className="h-4 w-4" />
                        <span>
                          {format(new Date(schedule.date), 'dd/MM/yyyy', { locale: ptBR })}
                        </span>
                      </div>
                      <div className="flex items-center space-x-1">
                        <Clock className="h-4 w-4" />
                        <span>{schedule.time}</span>
                      </div>
                    </CardDescription>
                  </div>
                  
                  {schedule.status === 'confirmed' && (
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleCancelSchedule(schedule.id)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <X className="h-4 w-4 mr-1" />
                      Cancelar
                    </Button>
                  )}
                </div>
              </CardHeader>
              
              {schedule.notes && (
                <CardContent>
                  <div className="text-sm text-gray-600">
                    <strong>Observações:</strong> {schedule.notes}
                  </div>
                </CardContent>
              )}
            </Card>
          ))
        )}
      </div>
    </div>
  );
};

export default Schedules;

