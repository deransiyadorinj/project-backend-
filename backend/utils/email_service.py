"""
Email Service for sending notifications
"""
from flask import current_app, render_template_string
from flask_mail import Mail, Message
from datetime import datetime

mail = Mail()


def init_mail(app):
    """Initialize Flask-Mail with app"""
    mail.init_app(app)


def is_email_configured():
    """Check if valid email configuration is present"""
    try:
        username = current_app.config.get('MAIL_USERNAME')
        password = current_app.config.get('MAIL_PASSWORD')
        if not username or not password:
            return False
        # Check if placeholder / dummy values
        str_user = str(username).lower()
        str_pass = str(password).lower()
        if 'your-email' in str_user or 'your-app-password' in str_pass or 'example.com' in str_user:
            return False
        return True
    except Exception:
        return False


def send_email(to_email, subject, body, html_body=None):
    """Send email using Flask-Mail safely without blocking if not configured"""
    if not is_email_configured():
        current_app.logger.info(f"Skipping email to {to_email} (SMTP credentials not configured or placeholder).")
        return True, 'Email skipped (credentials not configured)'

    try:
        msg = Message(
            subject=subject,
            recipients=[to_email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )

        msg.body = body
        if html_body:
            msg.html = html_body

        mail.send(msg)

        return True, 'Email sent successfully'

    except Exception as e:
        current_app.logger.error(f'Email sending failed: {str(e)}')
        return False, str(e)


def send_booking_confirmation(booking, booking_type='tour'):
    """Send booking confirmation email"""
    if not booking.email:
        return False, 'No email address provided'

    subject = f'Booking Confirmed - {booking.booking_reference} | Tamil Ji Holidays'

    if booking_type == 'tour':
        body = f"""
Dear {booking.full_name},

Your tour booking has been confirmed!

Booking Reference: {booking.booking_reference}
Destination: {booking.destination}
Travel Date: {booking.travel_date}
Passengers: {booking.passenger_count}
Status: {booking.status.upper()}

Our travel expert will contact you within 2 hours to discuss your journey details.

For immediate assistance:
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996

Thank you for choosing Tamil Ji Holidays!

Best regards,
Tamil Ji Holidays Team
Madurai, Tamil Nadu
"""
    else:
        body = f"""
Dear {booking.full_name},

Your vehicle booking has been confirmed!

Booking Reference: {booking.booking_reference}
Vehicle Type: {booking.vehicle_type}
Pickup Location: {booking.pickup_location}
Pickup Date: {booking.pickup_date}
Pickup Time: {booking.pickup_time or 'To be confirmed'}

Our team will contact you shortly with driver details.

For immediate assistance:
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996

Thank you for choosing Tamil Ji Holidays!

Best regards,
Tamil Ji Holidays Team
"""

    return send_email(booking.email, subject, body)


def send_welcome_email(user):
    """Send welcome email to new user"""
    if not user.email:
        return False, 'No email address provided'

    subject = 'Welcome to Tamil Ji Holidays!'

    body = f"""
Dear {user.full_name},

Welcome to Tamil Ji Holidays!

Your account has been successfully created.

Email: {user.email}
Phone: {user.phone}

You can now:
- Book tour packages
- Rent vehicles
- Get quick quotes
- Track your bookings
- Manage your profile

Start planning your next adventure!

Visit us: https://tamiljiholidays.com
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996

Best regards,
Tamil Ji Holidays Team
Madurai, Tamil Nadu
"Safe & Secured, Comfort Assured"
"""

    return send_email(user.email, subject, body)


def send_password_reset_email(user, reset_token):
    """Send password reset email"""
    if not user.email:
        return False, 'No email address provided'

    reset_url = f"{current_app.config['APP_URL']}/reset-password?token={reset_token}"

    subject = 'Password Reset - Tamil Ji Holidays'

    body = f"""
Dear {user.full_name},

We received a request to reset your password.

Click the link below to reset your password:
{reset_url}

This link will expire in 1 hour.

If you did not request this reset, please ignore this email.

Best regards,
Tamil Ji Holidays Team
"""

    return send_email(user.email, subject, body)


def send_quote_response(quote, quoted_price):
    """Send quote response email"""
    if not quote.email:
        return False, 'No email address provided'

    subject = f'Your Quote for {quote.destination} - Tamil Ji Holidays'

    body = f"""
Dear {quote.name},

Thank you for your inquiry!

Here's our quote for your trip:

Destination: {quote.destination}
Group Size: {quote.group_size or 'Not specified'}
Travel Date: {quote.travel_date or 'Flexible'}
Quoted Price: Rs. {quoted_price:,.2f}

This quote includes:
- Transportation in AC vehicle
- Driver allowance
- Toll and parking (basic)
- 24/7 on-trip support

To proceed with booking or for any modifications:
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996
Email: maduraitamiljiholidays@gmail.com

Looking forward to serving you!

Best regards,
Tamil Ji Holidays Team
"""

    return send_email(quote.email, subject, body)


def send_booking_status_update(booking, new_status, message=None):
    """Send booking status update email"""
    if not booking.email:
        return False

    status_messages = {
        'confirmed': 'Your booking has been confirmed!',
        'in_progress': 'Your trip is in progress.',
        'completed': 'Your trip has been completed. Thank you for traveling with us!',
        'cancelled': 'Your booking has been cancelled.'
    }

    subject = f'Booking Update - {booking.booking_reference} | Tamil Ji Holidays'

    body = f"""
Dear {booking.full_name},

{message or status_messages.get(new_status, f'Your booking status has been updated to: {new_status}')}

Booking Reference: {booking.booking_reference}

If you have any questions, please contact us:
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996

Best regards,
Tamil Ji Holidays Team
"""

    return send_email(booking.email, subject, body)


def send_contact_reply(contact_message, reply):
    """Send reply to contact message"""
    if not contact_message.email:
        return False

    subject = f'Re: {contact_message.subject} - Tamil Ji Holidays'

    body = f"""
Dear {contact_message.name},

Thank you for contacting Tamil Ji Holidays.

Our Response:
{reply}

Original Message:
{contact_message.message}

For further assistance:
Call: +91 98429 16996
WhatsApp: https://wa.me/919842916996

Best regards,
Tamil Ji Holidays Team
Madurai, Tamil Nadu
"""

    return send_email(contact_message.email, subject, body)
