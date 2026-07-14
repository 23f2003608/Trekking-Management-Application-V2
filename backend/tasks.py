import csv
import io
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, date, timedelta
from celery import shared_task
from flask import current_app
from extensions import db
from models import User, Trek, Booking, StaffProfile, Role

def send_email(to_address, subject, html_content, attachment_data=None, attachment_filename=None):
    """Utility function to send emails via standard smtplib."""
    msg = MIMEMultipart()
    msg['From'] = current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@trekkingapp.com')
    msg['To'] = to_address
    msg['Subject'] = subject

    msg.attach(MIMEText(html_content, 'html'))

    if attachment_data and attachment_filename:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment_data)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename={attachment_filename}')
        msg.attach(part)

    try:
        server = smtplib.SMTP(current_app.config.get('MAIL_SERVER'), current_app.config.get('MAIL_PORT'))
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


@shared_task(name="tasks.daily_trek_reminders")
def daily_trek_reminders():
    """Runs daily to look for treks starting tomorrow and sends alerts to registered users."""
    tomorrow = date.today() + timedelta(days=1)
    upcoming_treks = Trek.query.filter_by(start_date=tomorrow).all()

    reminders_sent = 0
    for trek in upcoming_treks:
        bookings = Booking.query.filter_by(trek_id=trek.id, status='Booked').all()
        for b in bookings:
            user = b.trekker
            html_body = f"""
            <h3>Pack your Bags, {user.username}!</h3>
            <p>This is a reminder that your upcoming trek <strong>{trek.name}</strong> at <strong>{trek.location}</strong> starts tomorrow ({trek.start_date.strftime('%Y-%m-%d')}).</p>
            <p><strong>Duration:</strong> {trek.duration} Days<br>
               <strong>Difficulty:</strong> {trek.difficulty}</p>
            <p>Please arrive at the base assembly point on time. Happy Trekking!</p>
            """
            send_email(user.email, f"Reminder: Your Trek '{trek.name}' starts tomorrow!", html_body)
            reminders_sent += 1
            
    return f"Daily reminder iteration completed. Sent {reminders_sent} emails."


@shared_task(name="tasks.monthly_admin_report")
def monthly_admin_report():
    """Runs on the 1st day of every month to compile stats for the Admin."""
    today = date.today()
    first_of_this_month = today.replace(day=1)
    last_day_of_prev_month = first_of_this_month - timedelta(days=1)
    first_of_prev_month = last_day_of_prev_month.replace(day=1)

                                             
    treks_conducted = Trek.query.filter(
        Trek.start_date >= first_of_prev_month,
        Trek.start_date <= last_day_of_prev_month
    ).count()

                                            
    total_participants = db.session.query(Booking.user_id).join(Trek).filter(
        Trek.start_date >= first_of_prev_month,
        Trek.start_date <= last_day_of_prev_month,
        Booking.status == 'Completed'
    ).distinct().count()

                                                  
    popular_treks_raw = db.session.query(
        Trek.name, db.func.count(Booking.id).label('booking_count')
    ).join(Booking).filter(
        Trek.start_date >= first_of_prev_month,
        Trek.start_date <= last_day_of_prev_month
    ).group_by(Trek.id).order_by(db.desc('booking_count')).limit(3).all()

    popular_rows = "".join([f"<li>{t[0]} ({t[1]} Bookings)</li>" for t in popular_treks_raw]) or "<li>No treks booked last month</li>"

    html_report = f"""
    <h2>Trekking Management System - Monthly Summary Report</h2>
    <p>Reporting Period: <strong>{first_of_prev_month.strftime('%B %Y')}</strong></p>
    <hr/>
    <ul>
        <li><strong>Total Treks Scheduled/Conducted:</strong> {treks_conducted}</li>
        <li><strong>Total Trekker Registrations Finalized:</strong> {total_participants}</li>
    </ul>
    <h3>Top Performing/Popular Itineraries:</h3>
    <ul>
        {popular_rows}
    </ul>
    <br/>
    <p>Generated automatically on {today.strftime('%Y-%m-%d')}.</p>
    """
    
    send_email("admin@trekking.com", f"Monthly Activity Report - {first_of_prev_month.strftime('%B %Y')}", html_report)
    return "Monthly report delivered to root system administrator account."


@shared_task(name="tasks.export_booking_history_csv")
def export_booking_history_csv(user_id, user_email):
    """Gathers booking logs for a specific trekker asynchronously and dispatches a CSV payload."""
    bookings = Booking.query.filter_by(user_id=user_id).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['User ID', 'Trek Name', 'Location', 'Booking Status', 'Start Date', 'End Date', 'Reservation Made On'])

    for b in bookings:
        writer.writerow([
            b.user_id,
            b.trek_event.name,
            b.trek_event.location,
            b.status,
            b.trek_event.start_date.strftime('%Y-%m-%d'),
            b.trek_event.end_date.strftime('%Y-%m-%d'),
            b.booking_date.strftime('%Y-%m-%d')
        ])

    csv_data = output.getvalue().encode('utf-8')
    output.close()

    html_body = """
    <h3>Your Trekking Export Is Ready!</h3>
    <p>As requested, your comprehensive booking and activity history data has been exported.</p>
    <p>Please find the generated CSV archive securely attached to this message.</p>
    """
    
    send_email(
        to_address=user_email,
        subject="Your Exported Trekking History Logs",
        html_content=html_body,
        attachment_data=csv_data,
        attachment_filename=f"booking_history_{user_id}_{date.today().strftime('%Y%m%d')}.csv"
    )
    return f"Export tracking sheet successfully routed to {user_email}"