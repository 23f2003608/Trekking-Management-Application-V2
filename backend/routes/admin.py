from flask import Blueprint, request, jsonify, current_app
from flask_security import auth_required, roles_required
from flask_security.utils import hash_password
from extensions import db
from models import User, Role, StaffProfile, Trek, Booking
from datetime import datetime
import uuid
from extensions import cache

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/api/admin/dashboard', methods=['GET'])
@auth_required('token')
@roles_required('Admin')
def admin_dashboard():
    try:
        total_users = User.query.join(User.roles).filter(Role.name == 'Trekker').count()
        total_treks = Trek.query.count()
        total_staff = StaffProfile.query.count()
        total_bookings = Booking.query.count()

        recent_treks = Trek.query.order_by(Trek.id.desc()).limit(5).all()
        trek_list = []
        for t in recent_treks:
            trek_list.append({
                "id": t.id,
                "name": t.name,
                "location": t.location,
                "status": t.status,
                "start_date": t.start_date.strftime('%Y-%m-%d') if t.start_date else "Not Scheduled",
                "end_date": t.end_date.strftime('%Y-%m-%d') if t.end_date else "Not Scheduled"
            })

        all_treks = Trek.query.order_by(Trek.id.desc()).all()
        trek_payload = []
        for t in all_treks:
            assigned_staff_name = t.assigned_staff.name if t.assigned_staff else None
            trek_payload.append({
                "id": t.id,
                "name": t.name,
                "location": t.location,
                "difficulty": t.difficulty,
                "duration": t.duration,
                "available_slots": t.available_slots,
                "total_slots": t.total_slots,
                "status": t.status,
                "start_date": t.start_date.strftime('%Y-%m-%d') if t.start_date else "Not Scheduled",
                "end_date": t.end_date.strftime('%Y-%m-%d') if t.end_date else "Not Scheduled",
                "staff_id": t.staff_id,
                "assigned_staff_name": assigned_staff_name
            })

        return jsonify({
            "total_users": total_users,
            "total_treks": total_treks,
            "total_staff": total_staff,
            "total_bookings": total_bookings,
            "recent_treks": trek_list,
            "treks": trek_payload
        }), 200

    except Exception as e:
        print(f"Dashboard Exception: {str(e)}")
        return jsonify({"message": "Internal structural breakdown log generated."}), 500
    
@admin_bp.route('/api/admin/users', methods=['GET'])
@auth_required('token')
@roles_required('Admin')
def get_all_users():
    users = User.query.all()
    result = []

    for u in users:
        user_roles = [role.name for role in u.roles]
        role_display = ", ".join(user_roles) if user_roles else "Trekker"
        
        result.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "is_active": u.active,
            "role": role_display
        })
        
    return jsonify(result), 200

@admin_bp.route('/api/admin/staff', methods=['POST'])
@auth_required('token')
@roles_required('Admin')
def add_staff():
    """Creates a unified User account and an associated Staff Profile."""
    data = request.get_json() or {}
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')
    name = data.get('name')
    contact_details = data.get('contact_details', '')

    if not email or not username or not password or not name:
        return jsonify({"message": "Missing mandatory user or profile fields"}), 400

    datastore = current_app.extensions['security'].datastore

    if datastore.find_user(email=email) or datastore.find_user(username=username):
        return jsonify({"message": "A user with this email or username already exists"}), 400

    try:
        staff_user = datastore.create_user(
            email=email,
            username=username,
            password=hash_password(password),
            roles=['Staff'],
            fs_uniquifier=uuid.uuid4().hex,
            active=True
        )
        db.session.flush()

        profile = StaffProfile(
            user_id=staff_user.id,
            name=name,
            contact_details=contact_details,
            status='Active'
        )
        db.session.add(profile)
        db.session.commit()

        return jsonify({"message": f"Staff member '{name}' successfully created!"}), 201 
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Failed to create staff: {str(e)}"}), 500

@admin_bp.route('/api/admin/staff', methods=['GET'])
@auth_required('token')
@roles_required('Admin')
def list_staff():
    """Lists all trek staff for assignments or monitoring."""
    staff_members = StaffProfile.query.all() 
    result = []
    for s in staff_members:
        assigned = [t.name for t in s.assigned_treks]
        
        result.append({
            "id": s.id,
            "user_id": s.user_id,
            "name": s.name,
            "contact_details": s.contact_details,
            "status": s.status,
            "username": s.user_account.username,
            "email": s.user_account.email,
            "is_active": s.user_account.is_active,
            "assigned_treks": assigned
        })
    return jsonify(result), 200


@admin_bp.route('/api/admin/treks', methods=['GET'])
@auth_required('token')
@roles_required('Admin')
def list_treks():
    treks = Trek.query.order_by(Trek.id.desc()).all()
    result = []
    for trek in treks:
        result.append({
            "id": trek.id,
            "name": trek.name,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "available_slots": trek.available_slots,
            "total_slots": trek.total_slots,
            "status": trek.status,
            "start_date": trek.start_date.strftime('%Y-%m-%d') if trek.start_date else None,
            "end_date": trek.end_date.strftime('%Y-%m-%d') if trek.end_date else None,
            "staff_id": trek.staff_id,
            "assigned_staff_name": trek.assigned_staff.name if trek.assigned_staff else None
        })
    return jsonify(result), 200


@admin_bp.route('/api/admin/treks', methods=['POST'])
@auth_required('token')
@roles_required('Admin')
def create_trek():
    """Creates a new trek route in the system."""
    data = request.get_json() or {}
    try:
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        
        total_slots = int(data.get('total_slots', data.get('available_slots', 0)))
        available_slots = int(data.get('available_slots', total_slots))

        new_trek = Trek(
            name=data['name'],
            location=data['location'],
            difficulty=data['difficulty'],
            duration=int(data['duration']),
            total_slots=total_slots,
            available_slots=available_slots,
            status=data.get('status', 'Pending'),
            start_date=start_date,
            end_date=end_date,
            staff_id=data.get('staff_id')
        )
        
        db.session.add(new_trek)
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Trek route created successfully!"}), 201 
    except KeyError as e:
        return jsonify({"message": f"Missing field: {str(e)}"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Server error: {str(e)}"}), 500

@admin_bp.route('/api/admin/treks/<int:trek_id>', methods=['PUT'])
@auth_required('token')
@roles_required('Admin')
def update_trek(trek_id):
    """Updates trek route information or reassigns staff management."""
    trek = Trek.query.get_or_404(trek_id)
    data = request.get_json() or {}
    
    try:
        if 'name' in data: trek.name = data['name']
        if 'location' in data: trek.location = data['location']
        if 'difficulty' in data: trek.difficulty = data['difficulty']
        if 'duration' in data: trek.duration = int(data['duration'])
        if 'available_slots' in data: trek.available_slots = int(data['available_slots'])
        if 'total_slots' in data: trek.total_slots = int(data['total_slots'])
        if 'status' in data: trek.status = data['status']
        if 'staff_id' in data: trek.staff_id = data['staff_id']
        
        if 'start_date' in data:
            trek.start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        if 'end_date' in data:
            trek.end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
            
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Trek parameters updated successfully."}), 200 
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Update failed: {str(e)}"}), 500


@admin_bp.route('/api/admin/users/<int:user_id>/toggle-status', methods=['POST'])
@auth_required('token')
@roles_required('Admin')
def toggle_user_status(user_id):
    """Toggles active/inactive flag to ban or reinstate users and staff dynamically."""
    user = User.query.get_or_404(user_id)
    
    if user.email == 'admin@trekking.com':
        return jsonify({"message": "Action forbidden: Cannot modify root admin status"}), 403

    user.is_active = not user.is_active
    db.session.commit()
    
    status_str = "activated" if user.is_active else "deactivated/blacklisted"
    return jsonify({"message": f"User account has been successfully {status_str}."}), 200 

@admin_bp.route('/api/admin/staff/<int:staff_id>', methods=['PUT'])
@auth_required('token')
@roles_required('Admin')
def edit_staff(staff_id):
    staff = StaffProfile.query.get_or_404(staff_id)
    data = request.get_json() or {}
    
    try:
        if 'name' in data: staff.name = data['name']
        if 'contact_details' in data: staff.contact_details = data['contact_details']
        db.session.commit()
        return jsonify({"message": "Staff details updated successfully."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Failed to update staff: {str(e)}"}), 500
    
    
@admin_bp.route('/api/admin/treks/<int:trek_id>', methods=['DELETE'])
@auth_required('token')
@roles_required('Admin')
def delete_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    try:
        db.session.delete(trek)
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Trek route deleted successfully."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Failed to delete trek: {str(e)}"}), 500
    

@admin_bp.route('/api/admin/bookings', methods=['GET'])
@auth_required('token')
@roles_required('Admin')
def get_all_bookings():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    result = []
    for b in bookings:
        result.append({
            "id": b.id,
            "trek_name": b.trek_event.name,
            "trekker_name": b.trekker.username,
            "trekker_email": b.trekker.email,
            "booking_date": b.booking_date.strftime('%Y-%m-%d %H:%M'),
            "status": b.status
        })
    return jsonify(result), 200