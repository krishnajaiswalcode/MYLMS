# MYLMS - Learning Management System with Streaks

A modern LMS with daily learning streaks and smart reminders.

## Features
- **Daily Learning Streaks** - Track consecutive learning days
- **Sequential Lessons** - Progress through courses in order
- **Weekend Flexibility** - Optional weekend learning
- **Smart Reminders** - Never miss a learning day
- **Mobile Responsive** - Built with Bootstrap 5
- **Blue Futuristic Theme** - Modern UI design
- **REST API** - API endpoints for mobile apps
- **Admin Dashboard** - Full admin interface

## Installation

1. Clone the repository
```bash
git clone https://github.com/krishnajaiswalcode/MYLMS.git
cd MYLMS
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run migrations
```bash
python manage.py migrate
```

5. Create a superuser
```bash
python manage.py createsuperuser
```

6. Load demo data (optional)
```bash
python manage.py load_demo_data
```

7. Run the development server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to access the application.

## Project Structure

```
MYLMS/
├── config/                 # Django settings and URLs
├── apps/                   # Django apps
│   ├── core/              # Core functionality
│   ├── users/             # User management
│   ├── Courses/           # Course management
│   └── Streaks/           # Streaks tracking
├── static/                # Static files (CSS, JS, images)
├── templates/             # HTML templates
├── media/                 # User uploaded files
└── requirements.txt       # Python dependencies
```

## Key Apps

### Users App
- Custom user model with profile features
- Registration and authentication
- Profile management

### Courses App
- Course and lesson management
- Progress tracking
- Sequential learning paths

### Streaks App
- Daily learning streak calculation
- Leaderboards
- Analytics and insights

### Core App
- Site-wide settings
- Global context processors
- Management commands

## API Endpoints

The application includes REST API endpoints for:
- User management
- Course data
- Progress tracking
- Streak information

## Technologies Used

- **Backend**: Django 4.x
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Database**: SQLite (development), PostgreSQL (production)
- **API**: Django REST Framework
- **Authentication**: Django's built-in auth system

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.