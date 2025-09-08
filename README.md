# Mini Task Management API

A RESTful API for managing tasks with user authentication, built with Flask and SQLite.

## Features

- User registration and JWT-based authentication
- Full CRUD operations for tasks
- Task filtering by status
- SQLite database with proper schema design
- Comprehensive unit tests
- Input validation and error handling

## Setup Instructions

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Installation

1. Clone or download the project files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file with your own values (especially change the secret keys!)
```

4. Run the application:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

### Running Tests

```bash
pytest test_app.py -v
```

## API Endpoints

### Authentication

#### Register User
```http
POST /register
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

#### Login
```http
POST /login
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

Returns JWT token for authentication.

### Tasks (Requires Authentication)

All task endpoints require the `Authorization: Bearer <token>` header.

#### Create Task
```http
POST /tasks
Authorization: Bearer <your_jwt_token>
Content-Type: application/json

{
    "title": "Task Title",
    "description": "Task Description",
    "status": "pending"
}
```

Status options: `pending`, `in_progress`, `done`

#### Get All Tasks
```http
GET /tasks
Authorization: Bearer <your_jwt_token>
```

Optional query parameter for filtering:
```http
GET /tasks?status=done
```

#### Get Single Task
```http
GET /tasks/{id}
Authorization: Bearer <your_jwt_token>
```

#### Update Task
```http
PUT /tasks/{id}
Authorization: Bearer <your_jwt_token>
Content-Type: application/json

{
    "title": "Updated Title",
    "description": "Updated Description",
    "status": "done"
}
```

#### Delete Task
```http
DELETE /tasks/{id}
Authorization: Bearer <your_jwt_token>
```

## Example API Calls

### 1. Register a new user
```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "secure123"}'
```

### 2. Login to get JWT token
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "secure123"}'
```

### 3. Create a new task
```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"title": "Complete project", "description": "Finish the task management API", "status": "pending"}'
```

### 4. Get all tasks
```bash
curl -X GET http://localhost:5000/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 5. Get tasks by status
```bash
curl -X GET "http://localhost:5000/tasks?status=done" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 6. Update a task
```bash
curl -X PUT http://localhost:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"status": "done"}'
```

### 7. Delete a task
```bash
curl -X DELETE http://localhost:5000/tasks/1 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Database Schema

### Users Table
- `id` (Integer, Primary Key)
- `username` (String, Unique, Not Null)
- `password_hash` (String, Not Null)

### Tasks Table
- `id` (Integer, Primary Key)
- `title` (String, Not Null)
- `description` (Text)
- `status` (String, Default: 'pending')
- `created_at` (DateTime)
- `updated_at` (DateTime)
- `user_id` (Integer, Foreign Key to Users)

## Design Choices

### Framework Selection
- **Flask**: Lightweight and flexible, perfect for a small API
- **SQLAlchemy**: Provides ORM capabilities and database abstraction
- **JWT**: Stateless authentication suitable for REST APIs

### Database Design
- **SQLite**: Simple setup, no external dependencies
- **User-Task Relationship**: One-to-many relationship ensuring data isolation
- **Timestamps**: Automatic tracking of creation and modification times

### Security Features
- **Password Hashing**: Uses Werkzeug's secure password hashing
- **JWT Authentication**: Stateless tokens with configurable expiration
- **User Isolation**: Users can only access their own tasks

### API Design
- **RESTful Conventions**: Standard HTTP methods and status codes
- **JSON Communication**: Consistent request/response format
- **Error Handling**: Comprehensive error messages and appropriate status codes
- **Input Validation**: Server-side validation for all inputs

### Testing Strategy
- **Unit Tests**: Comprehensive test coverage for all endpoints
- **Fixtures**: Reusable test setup for authentication and database
- **Edge Cases**: Testing for error conditions and invalid inputs

## Environment Variables

The application uses environment variables for configuration. Copy `.env.example` to `.env` and update the values:

- `JWT_SECRET_KEY`: Secret key for JWT token signing (MUST change in production)
- `SECRET_KEY`: Flask secret key (MUST change in production)  
- `DATABASE_URL`: Database connection string
- `JWT_ACCESS_TOKEN_EXPIRES`: Token expiration time in hours
- `FLASK_ENV`: Environment (development/production)
- `FLASK_DEBUG`: Debug mode (True/False)

## Project Structure
```
task-management-api/
├── app.py              # Main application file
├── test_app.py         # Unit tests
├── requirements.txt    # Python dependencies
├── README.md          # Documentation
├── .env               # Environment variables (create from .env.example)
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore file
└── tasks.db           # SQLite database (created on first run)
```