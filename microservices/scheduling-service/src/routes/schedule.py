from flask import Blueprint, jsonify, request
from datetime import datetime, date, time, timedelta
from src.models.schedule import Schedule, ServiceType, BusinessHours, db
from src.utils.auth import token_required, admin_required

schedule_bp = Blueprint('schedule', __name__)

@schedule_bp.route('/schedules/available', methods=['GET'])
def get_available_slots():
    """Get available time slots for a specific date"""
    try:
        date_str = request.args.get('date')
        service_type = request.args.get('service_type')
        
        if not date_str:
            return jsonify({'message': 'Date parameter is required (YYYY-MM-DD)'}), 400
        
        try:
            requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'message': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Don't allow booking in the past
        if requested_date < date.today():
            return jsonify({'message': 'Cannot book appointments in the past'}), 400
        
        # Get day of week (0=Monday, 6=Sunday)
        day_of_week = requested_date.weekday()
        
        # Get business hours for this day
        business_hours = BusinessHours.query.filter_by(
            day_of_week=day_of_week, 
            is_active=True
        ).first()
        
        if not business_hours:
            return jsonify({
                'date': date_str,
                'available_slots': [],
                'message': 'No business hours configured for this day'
            })
        
        # Get service duration (default 60 minutes)
        duration_minutes = 60
        if service_type:
            service = ServiceType.query.filter_by(name=service_type, is_active=True).first()
            if service:
                duration_minutes = service.duration_minutes
        
        # Generate time slots
        available_slots = []
        current_time = datetime.combine(requested_date, business_hours.start_time)
        end_time = datetime.combine(requested_date, business_hours.end_time)
        
        while current_time + timedelta(minutes=duration_minutes) <= end_time:
            slot_time = current_time.time()
            
            # Check if this slot is already booked
            existing_schedule = Schedule.query.filter_by(
                date=requested_date,
                time=slot_time,
                status='confirmed'
            ).first()
            
            available_slots.append({
                'time': slot_time.strftime('%H:%M'),
                'is_available': existing_schedule is None
            })
            
            current_time += timedelta(minutes=30)  # 30-minute intervals
        
        return jsonify({
            'date': date_str,
            'available_slots': available_slots
        })
        
    except Exception as e:
        return jsonify({'message': 'Error fetching available slots', 'error': str(e)}), 500

@schedule_bp.route('/schedules', methods=['POST'])
@token_required
def create_schedule():
    """Create a new appointment"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['date', 'time', 'service_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Parse date and time
        try:
            appointment_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
            appointment_time = datetime.strptime(data['time'], '%H:%M').time()
        except ValueError:
            return jsonify({'message': 'Invalid date or time format'}), 400
        
        # Don't allow booking in the past
        appointment_datetime = datetime.combine(appointment_date, appointment_time)
        if appointment_datetime < datetime.now():
            return jsonify({'message': 'Cannot book appointments in the past'}), 400
        
        # Check if slot is available
        existing_schedule = Schedule.query.filter_by(
            date=appointment_date,
            time=appointment_time,
            status='confirmed'
        ).first()
        
        if existing_schedule:
            return jsonify({'message': 'This time slot is already booked'}), 409
        
        # Verify service type exists
        service = ServiceType.query.filter_by(name=data['service_type'], is_active=True).first()
        if not service:
            return jsonify({'message': 'Invalid service type'}), 400
        
        # Create new schedule
        schedule = Schedule(
            user_id=request.current_user['user_id'],
            date=appointment_date,
            time=appointment_time,
            service_type=data['service_type'],
            notes=data.get('notes', ''),
            status='confirmed'
        )
        
        db.session.add(schedule)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment scheduled successfully',
            'schedule': schedule.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating schedule', 'error': str(e)}), 500

@schedule_bp.route('/schedules', methods=['GET'])
@token_required
def get_schedules():
    """Get user's schedules"""
    try:
        user_id = request.current_user['user_id']
        
        # Admin can see all schedules, users only their own
        if request.current_user.get('role') == 'admin':
            schedules = Schedule.query.all()
        else:
            schedules = Schedule.query.filter_by(user_id=user_id).all()
        
        return jsonify([schedule.to_dict() for schedule in schedules])
        
    except Exception as e:
        return jsonify({'message': 'Error fetching schedules', 'error': str(e)}), 500

@schedule_bp.route('/schedules/<string:schedule_id>', methods=['GET'])
@token_required
def get_schedule(schedule_id):
    """Get specific schedule"""
    try:
        schedule = Schedule.query.get_or_404(schedule_id)
        
        # Users can only access their own schedules unless they're admin
        if (request.current_user['user_id'] != schedule.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        return jsonify(schedule.to_dict())
        
    except Exception as e:
        return jsonify({'message': 'Error fetching schedule', 'error': str(e)}), 500

@schedule_bp.route('/schedules/<string:schedule_id>/cancel', methods=['PUT'])
@token_required
def cancel_schedule(schedule_id):
    """Cancel an appointment"""
    try:
        schedule = Schedule.query.get_or_404(schedule_id)
        
        # Users can only cancel their own schedules unless they're admin
        if (request.current_user['user_id'] != schedule.user_id and 
            request.current_user.get('role') != 'admin'):
            return jsonify({'message': 'Access denied'}), 403
        
        if schedule.status == 'cancelled':
            return jsonify({'message': 'Appointment is already cancelled'}), 400
        
        schedule.status = 'cancelled'
        schedule.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment cancelled successfully',
            'schedule': schedule.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error cancelling schedule', 'error': str(e)}), 500

# Service Types routes
@schedule_bp.route('/service-types', methods=['GET'])
def get_service_types():
    """Get all active service types"""
    try:
        services = ServiceType.query.filter_by(is_active=True).all()
        return jsonify([service.to_dict() for service in services])
    except Exception as e:
        return jsonify({'message': 'Error fetching service types', 'error': str(e)}), 500

@schedule_bp.route('/service-types', methods=['POST'])
@token_required
@admin_required
def create_service_type():
    """Create a new service type (admin only)"""
    try:
        data = request.json
        
        if not data.get('name'):
            return jsonify({'message': 'Service name is required'}), 400
        
        # Check if service already exists
        existing_service = ServiceType.query.filter_by(name=data['name']).first()
        if existing_service:
            return jsonify({'message': 'Service type already exists'}), 409
        
        service = ServiceType(
            name=data['name'],
            description=data.get('description', ''),
            duration_minutes=data.get('duration_minutes', 60),
            price=data.get('price', 0.0)
        )
        
        db.session.add(service)
        db.session.commit()
        
        return jsonify({
            'message': 'Service type created successfully',
            'service': service.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating service type', 'error': str(e)}), 500

# Business Hours routes
@schedule_bp.route('/business-hours', methods=['GET'])
def get_business_hours():
    """Get business hours"""
    try:
        hours = BusinessHours.query.filter_by(is_active=True).all()
        return jsonify([hour.to_dict() for hour in hours])
    except Exception as e:
        return jsonify({'message': 'Error fetching business hours', 'error': str(e)}), 500

@schedule_bp.route('/business-hours', methods=['POST'])
@token_required
@admin_required
def create_business_hours():
    """Create business hours (admin only)"""
    try:
        data = request.json
        
        required_fields = ['day_of_week', 'start_time', 'end_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'{field} is required'}), 400
        
        # Parse times
        try:
            start_time = datetime.strptime(data['start_time'], '%H:%M').time()
            end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'message': 'Invalid time format. Use HH:MM'}), 400
        
        if start_time >= end_time:
            return jsonify({'message': 'Start time must be before end time'}), 400
        
        # Check if business hours already exist for this day
        existing_hours = BusinessHours.query.filter_by(
            day_of_week=data['day_of_week'],
            is_active=True
        ).first()
        
        if existing_hours:
            return jsonify({'message': 'Business hours already exist for this day'}), 409
        
        hours = BusinessHours(
            day_of_week=data['day_of_week'],
            start_time=start_time,
            end_time=end_time
        )
        
        db.session.add(hours)
        db.session.commit()
        
        return jsonify({
            'message': 'Business hours created successfully',
            'hours': hours.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error creating business hours', 'error': str(e)}), 500

