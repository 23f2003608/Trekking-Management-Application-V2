from flask import Blueprint, request, jsonify
from flask_security import auth_required, roles_required, current_user
from extensions import db, cache
from models import Trek, Booking, User
from tasks import export_booking_history_csv

user_bp = Blueprint('user', __name__)

@user_bp.route('/api/treks', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=60, query_string=True)
def list_and_search_treks():
    """Allows Trekkers to browse open treks, or search and filter them dynamically."""
    query = Trek.query.filter(Trek.status.in_(['Approved', 'Open']))
    
    location = request.args.get('location')
    difficulty = request.args.get('difficulty')
    max_duration = request.args.get('duration')
    search_name = request.args.get('search')

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if difficulty:
        query = query.filter(Trek.difficulty.ilike(difficulty))
    if max_duration:
        try:
            query = query.filter(Trek.duration <= int(max_duration))
        except ValueError:
            pass
    if search_name:
        query = query.filter(Trek.name.ilike(f"%{search_name}%"))

    treks = query.all()
    result = []
    for t in treks:
        result.append({
            "id": t.id,
            "name": t.name,
            "location": t.location,
            "difficulty": t.difficulty,
            "duration": t.duration,
            "available_slots": t.available_slots,
            "status": t.status,
            "start_date": t.start_date.strftime('%Y-%m-%d'),
            "end_date": t.end_date.strftime('%Y-%m-%d')
        })
    return jsonify(result), 200


@user_bp.route('/api/user/export-history', methods=['POST'])
@auth_required('token')
@roles_required('Trekker')
def trigger_history_export():
    """Spins off an async Celery worker task to compile and email booking history as a CSV file."""
    export_booking_history_csv.delay(current_user.id, current_user.email)
    return jsonify({"message": "Export job initiated successfully. You will receive an alert with your file via email shortly!"}), 202


@user_bp.route('/api/bookings', methods=['POST'])
@auth_required('token')
@roles_required('Trekker')
def book_trek():
    data = request.get_json() or {}
    trek_id = data.get('trek_id')
    
    if not trek_id:
        return jsonify({"message": "Trek ID is mandatory"}), 400

    trek = Trek.query.with_for_update().get(trek_id)
    if not trek:
        return jsonify({"message": "Trek route matching ID not found"}), 404

    if trek.status != 'Open':
        return jsonify({"message": "Booking blocked: Registration status is not 'Open'."}), 400

    existing_booking = Booking.query.filter_by(user_id=current_user.id, trek_id=trek_id).first()
    if existing_booking:
        return jsonify({"message": "You have already registered for this trekking itinerary"}), 400

    if trek.available_slots <= 0:
        return jsonify({"message": "Registration failure: No slots left."}), 400

    try:
        new_booking = Booking(
            user_id=current_user.id,
            trek_id=trek.id,
            status='Booked'
        )
        trek.available_slots -= 1
        
        db.session.add(new_booking)
        db.session.commit()
        
        cache.clear()
        return jsonify({"message": "Trek booked successfully!"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Booking workflow aborted: {str(e)}"}), 500


@user_bp.route('/api/bookings/<int:booking_id>/cancel', methods=['POST'])
@auth_required('token')
@roles_required('Trekker')
def cancel_booking(booking_id):
    """Allows Trekkers to cancel their bookings if the trek hasn't started or completed."""
    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({"message": "Booking not found."}), 404
    
    if booking.user_id != current_user.id:
        return jsonify({"message": "Access denied."}), 403

    if booking.status == 'Cancelled':
        return jsonify({"message": "Booking is already cancelled."}), 400

    trek = Trek.query.with_for_update().get(booking.trek_id)
    if not trek:
        return jsonify({"message": "Associated trek not found."}), 404

    if trek.status in ['Started', 'Completed']:
        return jsonify({"message": f"Cannot cancel: Trek has already {trek.status.lower()}."}), 400

    try:
        booking.status = 'Cancelled'
        trek.available_slots += 1

        db.session.commit()
        cache.clear()
        return jsonify({"message": "Booking cancelled successfully. Your slot has been released."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Cancellation failed: {str(e)}"}), 500


@user_bp.route('/api/user/dashboard', methods=['GET'])
@auth_required('token')
@roles_required('Trekker')
def user_dashboard():
    user_bookings = Booking.query.filter_by(user_id=current_user.id).all()
    history = []
    for b in user_bookings:
        history.append({
            "booking_id": b.id,
            "trek_id": b.trek_id,
            "trek_name": b.trek_event.name,
            "location": b.trek_event.location,
            "start_date": b.trek_event.start_date.strftime('%Y-%m-%d'),
            "end_date": b.trek_event.end_date.strftime('%Y-%m-%d'),
            "booking_date": b.booking_date.strftime('%Y-%m-%d'),
            "booking_status": b.status,
            "trek_status": b.trek_event.status
        })
    return jsonify({
        "username": current_user.username,
        "email": current_user.email,
        "history": history
    }), 200


@user_bp.route('/api/user/profile', methods=['PUT'])
@auth_required('token')
@roles_required('Trekker')
def edit_profile():
    data = request.get_json() or {}
    username = data.get('username')
    
    if username:
        existing = User.query.filter(User.username == username, User.id != current_user.id).first()
        if existing:
            return jsonify({"message": "Username is already taken"}), 400
        current_user.username = username
        
    try:
        db.session.commit()
        return jsonify({"message": "Profile updated successfully."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Profile update failed: {str(e)}"}), 500