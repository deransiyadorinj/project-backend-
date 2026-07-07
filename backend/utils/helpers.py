"""
Helper Utilities
"""
from datetime import datetime, timedelta
from flask import jsonify, request
import locale


def generate_response(success=True, message='', data=None, status_code=200):
    """Generate standardized API response"""
    response = {
        'success': success,
        'message': message
    }

    if data is not None:
        response['data'] = data

    return jsonify(response), status_code


def paginate_query(query, page=None, per_page=None, default_per_page=10):
    """Paginate SQLAlchemy query results"""
    page = page or request.args.get('page', 1, type=int)
    per_page = per_page or request.args.get('per_page', default_per_page, type=int)

    # Limit max per_page
    per_page = min(per_page, 100)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return {
        'items': [item.to_dict() for item in pagination.items],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total_items': pagination.total,
            'total_pages': pagination.pages,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next,
            'prev_page': pagination.prev_num if pagination.has_prev else None,
            'next_page': pagination.next_num if pagination.has_next else None
        }
    }


def format_currency(amount, currency='INR'):
    """Format amount as Indian currency"""
    if amount is None:
        return None

    try:
        # Indian number format (lakhs, crores)
        amount = float(amount)

        if amount >= 10000000:  # 1 crore
            formatted = f'Rs. {amount/10000000:.2f} Cr'
        elif amount >= 100000:  # 1 lakh
            formatted = f'Rs. {amount/100000:.2f} L'
        else:
            formatted = f'Rs. {amount:,.2f}'

        return formatted
    except (ValueError, TypeError):
        return None


def get_date_range_filter(query, date_field, start_date=None, end_date=None):
    """Apply date range filter to query"""
    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(date_field >= start)
        except ValueError:
            pass

    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(date_field <= end)
        except ValueError:
            pass

    return query


def extract_fields(data, fields):
    """Extract specific fields from dictionary"""
    return {field: data.get(field) for field in fields if field in data}


def calculate_vehicle_cost(vehicle_type, estimated_km, rental_type):
    """Calculate estimated vehicle cost based on type and distance"""
    # Per km rates for different vehicles
    rates = {
        'sedan': 14,
        'innova': 20,
        'fortuner': 26,
        'tempo_traveller': 30,
        'mini_bus': 45,
        'luxury_coach': 70,
        'super_luxury': 90,
        'volvo_sleeper': 100,
        'volvo_multi_axle': 80
    }

    # Driver bata per day
    driver_bata = {
        'sedan': 300,
        'innova': 400,
        'fortuner': 500,
        'tempo_traveller': 500,
        'mini_bus': 600,
        'luxury_coach': 800,
        'super_luxury': 1000,
        'volvo_sleeper': 1200,
        'volvo_multi_axle': 1000
    }

    rate_per_km = rates.get(vehicle_type, 20)
    bata = driver_bata.get(vehicle_type, 500)

    km = float(estimated_km or 0)

    if rental_type == 'local':
        # Local trips include driver bata
        return rate_per_km * km + bata
    else:
        # Outstation - minimum 250km/day
        min_km = max(km, 250)
        return rate_per_km * min_km + bata


def get_booking_status_color(status):
    """Get color class for booking status"""
    colors = {
        'pending': 'warning',
        'confirmed': 'info',
        'in_progress': 'primary',
        'completed': 'success',
        'cancelled': 'danger'
    }
    return colors.get(status, 'secondary')


def generate_date_options(months_ahead=6):
    """Generate date options for date pickers"""
    options = []
    today = datetime.now().date()

    for i in range(months_ahead * 30):
        date = today + timedelta(days=i)

        # Skip past dates and today for travel
        if date <= today:
            continue

        options.append({
            'value': date.isoformat(),
            'label': date.strftime('%d %b %Y'),
            'day': date.strftime('%A')
        })

    return options


def mask_phone(phone):
    """Mask phone number for privacy"""
    if not phone or len(phone) < 4:
        return phone
    return phone[:3] + '****' + phone[-3:]


def mask_email(email):
    """Mask email address for privacy"""
    if not email or '@' not in email:
        return email

    name, domain = email.split('@')
    masked_name = name[0] + '***' + name[-1] if len(name) > 2 else name[0] + '***'
    return masked_name + '@' + domain
