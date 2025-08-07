# Fitness Studio Booking API

A Django REST API for managing fitness class bookings at a fictional fitness studio with user authentication.

## Features

- User authentication using Django's built-in User model
- Token-based authentication for API access
- View available fitness classes (Yoga, Zumba, HIIT)
- Book classes with validation (requires authentication)
- View bookings for authenticated users
- Timezone management (IST)
- Comprehensive error handling and logging

## API Endpoints

### Authentication

#### POST /api/token
Get authentication token for a user.

**Request:**
```json
{
  "username": "john_doe",
  "password": "password123"
}
```

**Response:**
```json
{
  "token": "your-auth-token-here"
}
```

### GET /api/classes
Returns a list of all upcoming fitness classes with available slots. (No authentication required)

**Response:**
```json
[
  {
    "id": 1,
    "game_type": {
      "id": 1,
      "fitness_class": "YOGA"
    },
    "start_time": "2025-08-04T18:30:00Z",
    "end_time": "2025-08-04T19:30:00Z",
    "instructor": {
      "id": 1,
      "name": "Sarah Johnson"
    },
    "available_slots": 15
  }
]
```

### POST /api/book
Books a class for the authenticated user. (Requires authentication)

**Headers:**
```
Authorization: Token your-auth-token-here
```

**Request:**
```json
{
  "class_id": 1,
  "client_name": "John Doe"
}
```

**Response:**
```json
{
  "message": "Booking successful",
  "booking_id": 1,
  "class_name": "YOGA",
  "instructor": "Sarah Johnson",
  "start_time": "2025-08-04T18:30:00Z",
  "available_slots_remaining": 14
}
```

### GET /api/bookings
Returns all bookings for the authenticated user. (Requires authentication)

**Headers:**
```
Authorization: Token your-auth-token-here
```

**Response:**
```json
[
  {
    "id": 1,
    "class_name": "YOGA",
    "instructor": "Sarah Johnson",
    "session_details": {
      "start_time": "2025-08-04T18:30:00Z",
      "end_time": "2025-08-04T19:30:00Z",
      "available_slots": 14
    },
    "client_name": "John Doe",
    "user_email": "john@example.com"
  }
]
```

## Setup and Installation

1. Clone the repository
2. Create a virtual environment: `python -m venv env`
3. Activate the virtual environment: `source env/bin/activate`
4. Install dependencies: `pip install django djangorestframework`
5. Run migrations: `python manage.py migrate`
6. Populate sample data: `python manage.py populate_data`
7. Start the server: `python manage.py runserver`

## Sample Users

The populate_data command creates these test users:

- **Username:** john_doe, **Email:** john@example.com, **Password:** password123
- **Username:** jane_smith, **Email:** jane@example.com, **Password:** password123
- **Username:** mike_wilson, **Email:** mike@example.com, **Password:** password123

## Authentication

The API uses token-based authentication:

1. Get a token: `POST /api/token` with username and password
2. Include the token in subsequent requests: `Authorization: Token your-token`

## Testing

Run the test suite:
```bash
python manage.py test app.tests
```

## Error Handling

The API handles various error cases:
- Booking a class with no available slots
- Booking a class that has already started
- Duplicate bookings for the same user
- Missing required fields
- Invalid class IDs
- Unauthenticated access to protected endpoints

## Timezone Management

The application is configured to use IST (Asia/Kolkata) timezone. All datetime fields are stored and returned in the configured timezone.

## Logging

The application includes comprehensive logging that records:
- Successful bookings
- Error conditions
- API requests and responses

Logs are written to both console and a file (`fitness_studio.log`). 