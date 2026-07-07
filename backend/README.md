# Tamil Ji Holidays - Flask Backend API

A production-ready Flask + MySQL backend for the Tamil Ji Holidays travel agency website.

## Features

- JWT Authentication (User & Admin)
- Tour Package Management
- Tour Booking System
- Vehicle Rental Booking
- Quick Quote System
- Contact Form Management
- Admin Dashboard with Statistics
- Email Notifications
- Role-Based Access Control
- Input Validation & Error Handling
- CORS Support
- RESTful API Design

## Quick Start

### Prerequisites

- Python 3.9+
- MySQL 8.0+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Create MySQL database**
   ```bash
   mysql -u root -p < database.sql
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | development |
| `SECRET_KEY` | Flask secret key | (change in production) |
| `JWT_SECRET_KEY` | JWT signing key | (change in production) |
| `MYSQL_HOST` | MySQL host | localhost |
| `MYSQL_PORT` | MySQL port | 3306 |
| `MYSQL_USER` | MySQL username | root |
| `MYSQL_PASSWORD` | MySQL password | (required) |
| `MYSQL_DB` | Database name | tamil_ji_holidays |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:3000 |
| `MAIL_SERVER` | SMTP server | smtp.gmail.com |
| `MAIL_PORT` | SMTP port | 587 |
| `MAIL_USERNAME` | Email username | (required for email) |
| `MAIL_PASSWORD` | Email password/app key | (required for email) |

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | User login |
| POST | `/api/auth/admin/login` | Admin login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/profile` | Get user profile |
| PUT | `/api/auth/profile` | Update profile |
| POST | `/api/auth/change-password` | Change password |
| POST | `/api/auth/refresh` | Refresh access token |

### Tour Bookings

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/tour-bookings` | Create tour booking |
| GET | `/api/tour-bookings` | List tour bookings |
| GET | `/api/tour-bookings/<id>` | Get single booking |
| POST | `/api/tour-bookings/<id>/cancel` | Cancel booking |

### Vehicle Bookings

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/vehicle-bookings` | Create vehicle booking |
| GET | `/api/vehicle-bookings` | List vehicle bookings |
| GET | `/api/vehicle-bookings/<id>` | Get single booking |
| POST | `/api/vehicle-bookings/<id>/cancel` | Cancel booking |

### Quick Quotes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/quotes` | Submit quote request |
| GET | `/api/quotes` | List quotes (admin) |
| PUT | `/api/quotes/<id>` | Update quote (admin) |

### Contact Form

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/contact` | Submit contact message |
| GET | `/api/contact` | List messages (admin) |
| POST | `/api/contact/<id>/reply` | Reply to message (admin) |

### Tour Packages

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/packages` | List packages |
| GET | `/api/packages/featured` | Featured packages |
| GET | `/api/packages/<id>` | Get package details |
| POST | `/api/packages` | Create package (admin) |
| PUT | `/api/packages/<id>` | Update package (admin) |

### Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/dashboard` | Dashboard statistics |
| GET | `/api/admin/users` | List users |
| PUT | `/api/admin/users/<id>` | Update user |
| GET | `/api/admin/bookings` | All bookings |
| GET | `/api/admin/staff` | List admin staff |

## Sample Requests

### Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "9876543210",
    "password": "password123"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'
```

### Create Tour Booking
```bash
curl -X POST http://localhost:5000/api/tour-bookings \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "phone": "9876543210",
    "email": "john@example.com",
    "trip_type": "family_tour",
    "from_location": "Madurai",
    "destination": "Kerala",
    "travel_date": "2025-07-15",
    "return_date": "2025-07-20",
    "passenger_count": 4,
    "vehicle_preference": "innova"
  }'
```

### Create Vehicle Booking
```bash
curl -X POST http://localhost:5000/api/vehicle-bookings \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "phone": "9876543210",
    "vehicle_type": "innova",
    "rental_type": "outstation_round_trip",
    "pickup_location": "Madurai",
    "drop_location": "Rameshwaram",
    "pickup_date": "2025-07-15",
    "pickup_time": "06:00",
    "passenger_count": 6
  }'
```

### Submit Quick Quote
```bash
curl -X POST http://localhost:5000/api/quotes \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "9876543210",
    "destination": "Ooty",
    "group_size": 8,
    "travel_date": "2025-07-15",
    "description": "Weekend trip with family"
  }'
```

### Submit Contact Form
```bash
curl -X POST http://localhost:5000/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "9876543210",
    "email": "john@example.com",
    "subject": "tour_enquiry",
    "message": "I want to know about Kerala packages"
  }'
```

### Admin Login
```bash
curl -X POST http://localhost:5000/api/auth/admin/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@tamiljiholidays.com",
    "password": "admin123"
  }'
```

### Get Dashboard Stats (Admin)
```bash
curl -X GET http://localhost:5000/api/admin/dashboard \
  -H "Authorization: Bearer <admin_token>"
```

## Database Schema

### Tables

- **users** - Customer accounts
- **admins** - Admin staff accounts
- **tour_packages** - Available tour packages
- **tour_bookings** - Tour booking records
- **vehicle_bookings** - Vehicle rental records
- **quote_requests** - Quick quote submissions
- **contact_messages** - Contact form messages

## Default Admin Account

After running `database.sql`, a default admin account is created:

- **Email:** admin@tamiljiholidays.com
- **Password:** admin123

Change this password immediately after first login.

## Frontend Integration

Update your frontend JavaScript to use these API endpoints:

```javascript
// API Base URL
const API_URL = 'http://localhost:5000/api';

// Example: Tour Booking Form
async function submitTourBooking(formData) {
  const response = await fetch(`${API_URL}/tour-bookings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
  });
  return response.json();
}

// Example: Vehicle Booking Form
async function submitVehicleBooking(formData) {
  const response = await fetch(`${API_URL}/vehicle-bookings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
  });
  return response.json();
}

// Example: Quick Quote Form
async function submitQuote(formData) {
  const response = await fetch(`${API_URL}/quotes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
  });
  return response.json();
}

// Example: Contact Form
async function submitContact(formData) {
  const response = await fetch(`${API_URL}/contact`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData)
  });
  return response.json();
}

// Example: User Registration
async function register(userData) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(userData)
  });
  return response.json();
}

// Example: User Login
async function login(credentials) {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credentials)
  });
  return response.json();
}
```

## Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Nginx + Gunicorn

1. Install Gunicorn:
   ```bash
   pip install gunicorn
   ```

2. Create systemd service `/etc/systemd/system/tamilji-api.service`:
   ```ini
   [Unit]
   Description=Tamil Ji Holidays API
   After=network.target

   [Service]
   User=www-data
   Group=www-data
   WorkingDirectory=/path/to/backend
   Environment="PATH=/path/to/backend/venv/bin"
   ExecStart=/path/to/backend/venv/bin/gunicorn -w 4 -b unix:tamilji.sock -m 007 app:app
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

3. Configure Nginx:
   ```nginx
   server {
       listen 80;
       server_name api.tamiljiholidays.com;

       location / {
           include proxy_params;
           proxy_pass http://unix:/path/to/backend/tamilji.sock;
       }
   }
   ```

### Environment Variables for Production

Set these in your production environment:
- `FLASK_ENV=production`
- `SECRET_KEY` - Use a secure random key
- `JWT_SECRET_KEY` - Use a secure random key
- Secure MySQL credentials
- Production SMTP settings

## Folder Structure

```
backend/
├── app.py                 # Main application
├── config.py              # Configuration
├── requirements.txt       # Python dependencies
├── database.sql          # MySQL schema
├── .env.example          # Environment template
├── models/
│   ├── __init__.py
│   ├── user.py           # User & Admin models
│   ├── booking.py        # Tour & Vehicle booking models
│   ├── inquiry.py        # Quote & Contact models
│   └── package.py        # Tour package model
├── controllers/
│   ├── __init__.py
│   ├── auth_controller.py
│   ├── booking_controller.py
│   ├── quote_controller.py
│   ├── contact_controller.py
│   ├── admin_controller.py
│   └── package_controller.py
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py
│   ├── booking_routes.py
│   ├── quote_routes.py
│   ├── contact_routes.py
│   ├── admin_routes.py
│   └── package_routes.py
├── middleware/
│   ├── __init__.py
│   ├── auth.py           # JWT authentication
│   └── errors.py         # Error handlers
└── utils/
    ├── __init__.py
    ├── validators.py     # Input validation
    ├── helpers.py        # Helper functions
    └── email_service.py  # Email notifications
```

## License

Copyright 2025 Tamil Ji Holidays. All Rights Reserved.

## Support

For issues or questions:
- Phone: +91 98429 16996
- Email: maduraitamiljiholidays@gmail.com
