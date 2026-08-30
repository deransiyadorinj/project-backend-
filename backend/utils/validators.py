"""
Input Validation Utilities
"""
import re
from email_validator import validate_email as email_validate, EmailNotValidError


def validate_email(email):
    """Validate email format"""
    if not email:
        return False, 'Email is required'

    try:
        email_validate(email, check_deliverability=False)
        return True, None
    except EmailNotValidError as e:
        return False, str(e)


def validate_phone(phone):
    """Validate Indian phone number"""
    if not phone:
        return False, 'Phone number is required'

    # Remove spaces, dashes, and country code prefix
    cleaned_phone = re.sub(r'[\s\-\(\)]', '', phone)

    # Indian phone patterns
    # Mobile: 10 digits starting with 6-9
    # With +91: +91 followed by 10 digits
    patterns = [
        r'^[6-9]\d{9}$',  # 10 digit mobile
        r'^\+91[6-9]\d{9}$',  # With country code
        r'^91[6-9]\d{9}$',  # With country code (no +)
        r'^0[6-9]\d{9}$',  # With leading 0
    ]

    for pattern in patterns:
        if re.match(pattern, cleaned_phone):
            # Normalize to 10 digit format
            if cleaned_phone.startswith('+91'):
                cleaned_phone = cleaned_phone[3:]
            elif cleaned_phone.startswith('91') and len(cleaned_phone) == 12:
                cleaned_phone = cleaned_phone[2:]
            elif cleaned_phone.startswith('0'):
                cleaned_phone = cleaned_phone[1:]

            return True, cleaned_phone

    return False, 'Invalid Indian phone number format'


def validate_password(password):
    """Validate password strength"""
    if not password:
        return False, 'Password is required'

    if len(password) < 8:
        return False, 'Password must be at least 8 characters long'

    if len(password) > 128:
        return False, 'Password is too long'

    # Check for at least one letter and one number
    has_letter = re.search(r'[a-zA-Z]', password)
    has_number = re.search(r'\d', password)

    if not has_letter:
        return False, 'Password must contain at least one letter'

    if not has_number:
        return False, 'Password must contain at least one number'

    return True, None


def validate_required_fields(data, required_fields):
    """Validate that all required fields are present and not empty"""
    errors = []
    missing_fields = []

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == '':
            missing_fields.append(field)

    if missing_fields:
        errors.append(f"Missing required fields: {', '.join(missing_fields)}")

    return len(errors) == 0, errors


def sanitize_input(text, max_length=None):
    """Sanitize user input text"""
    if not text:
        return None

    # Strip whitespace
    text = text.strip()

    # Remove potentially dangerous HTML/script tags
    text = re.sub(r'<[^>]*>', '', text)

    # Truncate if max_length specified
    if max_length and len(text) > max_length:
        text = text[:max_length]

    return text


def validate_booking_data(data, booking_type='tour'):
    """Validate booking data"""
    errors = []

    # Validate phone
    if 'phone' in data:
        valid, phone = validate_phone(data['phone'])
        if not valid:
            errors.append(phone)

    # Validate email if provided
    if data.get('email'):
        valid, msg = validate_email(data['email'])
        if not valid:
            errors.append(msg)

    # Validate passenger count
    if 'passenger_count' in data:
        count = data.get('passenger_count')
        if not isinstance(count, int) or count < 1 or count > 100:
            errors.append('Passenger count must be between 1 and 100')

    # Validate tour specific fields
    if booking_type == 'tour':
        if not data.get('travel_date'):
            errors.append('Travel date is required')

        if not data.get('destination'):
            errors.append('Destination is required')

    # Validate vehicle specific fields
    if booking_type == 'vehicle':
        if not data.get('pickup_date'):
            errors.append('Pickup date is required')

        if not data.get('pickup_location'):
            errors.append('Pickup location is required')

    return len(errors) == 0, errors


def validate_contact_data(data):
    """Validate contact form data"""
    errors = []

    if not data.get('name'):
        errors.append('Name is required')

    if 'phone' in data:
        valid, _ = validate_phone(data['phone'])
        if not valid:
            errors.append('Invalid phone number')

    if data.get('email'):
        valid, _ = validate_email(data['email'])
        if not valid:
            errors.append('Invalid email address')

    if not data.get('message'):
        errors.append('Message is required')

    return len(errors) == 0, errors
