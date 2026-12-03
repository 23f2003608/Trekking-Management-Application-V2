from flask import Blueprint, request, jsonify
from flask_security import auth_required, roles_required, current_user
from extensions import db
from models import StaffProfile, Trek, Booking
from extensions import cache

staff_bp = Blueprint('staff', __name__)

def get_current_staff_profile():
    if not current_user or not current_user.is_active:
        return None
    return current_user.staff_profile

@staff_bp.route('/api/staff/dashboard', methods=['GET'])
@auth_required('token')
@roles_required('Staff')
def staff_dashboard():
    """Displays assigned treks and basic enrollment statistics[cite: 113]."""
    staff_prof = get_current_staff_profile()
    if not staff_prof or staff_prof.status != 'Active':
        return jsonify({"message": "Staff profile is inactive or missing"}), 403 

    assigned_treks = Trek.query.filter_by(staff_id=staff_prof.id).all()
    result = []
    for t in assigned_treks:
        reg_users_count = Booking.query.filter_by(trek_id=t.id, status='Booked').count()
        result.append({
            "id": t.id,
            "name": t.name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration": t.duration,
            "slots_left": t.available_slots,
            "status": t.status,
            "start_date": t.start_date.strftime('%Y-%m-%d'),
            "end_date": t.end_date.strftime('%Y-%m-%d'),
            "registered_participants_count": reg_users_count
        })
    return jsonify(result), 200

@staff_bp.route('/api/staff/treks/<int:trek_id>', methods=['PUT'])
@auth_required('token')
@roles_required('Staff')
def staff_update_trek(trek_id):
    """Allows assigned staff to update slots, toggle Open/Closed status, or mark as Completed[cite: 117, 119]."""
    staff_prof = get_current_staff_profile()
    if not staff_prof or staff_prof.status != 'Active':
        return jsonify({"message": "Staff account is inactive"}), 403

    trek = Trek.query.get_or_404(trek_id)
    
    if trek.staff_id != staff_prof.id:
        return jsonify({"message": "Unauthorized: You are not assigned to manage this trek"}), 403

    data = request.get_json() or {}
    
    if 'available_slots' in data:
        trek.available_slots = int(data['available_slots'])
    if 'status' in data:
        allowed_statuses = ['Open', 'Closed', 'Started', 'Completed']
        if data['status'] in allowed_statuses:
            trek.status = data['status']
            if trek.status == 'Completed':
                bookings = Booking.query.filter_by(trek_id=trek.id, status='Booked').all()
                for b in bookings:
                    b.status = 'Completed'
        else:
            return jsonify({"message": f"Invalid status assignment. Must be one of: {allowed_statuses}"}), 400

    try:
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Trek details updated successfully."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Failed to update trek: {str(e)}"}), 500

@staff_bp.route('/api/staff/treks/<int:trek_id>/participants', methods=['GET'])
@auth_required('token')
@roles_required('Staff')
def view_participants(trek_id):
    """View names and contact details of users registered for an assigned trek[cite: 118]."""
    staff_prof = get_current_staff_profile()
    if not staff_prof or staff_prof.status != 'Active':
        return jsonify({"message": "Staff account is inactive"}), 403

    trek = Trek.query.get_or_404(trek_id)
    if trek.staff_id != staff_prof.id:
        return jsonify({"message": "Unauthorized: Access denied"}), 403 

    bookings = Booking.query.filter_by(trek_id=trek.id).all()
    participants = []
    for b in bookings:
        participants.append({
            "booking_id": b.id,
            "user_id": b.user_id,
            "username": b.trekker.username,
            "email": b.trekker.email,
            "booking_date": b.booking_date.strftime('%Y-%m-%d %H:%M:%S'),
            "status": b.status
        })
    return jsonify(participants), 200