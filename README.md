WebTalk - Social Networking Platform
https://img.shields.io/badge/Django-4.2.8-green
https://img.shields.io/badge/Bootstrap-5.3.0-purple
https://img.shields.io/badge/Python-3.8+-blue

A full-featured social networking platform built with Django that allows users to connect, share content, and interact with friends.

🚀 Features
👥 User Authentication - Secure registration and login system

📝 Post Management - Create, view, and interact with posts

🖼️ Image Uploads - Share posts with images

🤝 Friend System - Send/accept friend requests and manage friendships

💬 Social Interactions - Like and comment on posts

🔍 User Discovery - Search for and view other users' profiles

📱 Responsive Design - Works perfectly on desktop and mobile devices

🛠️ Installation & Setup
Prerequisites
Python 3.8 or higher

pip (Python package manager)

Quick Start
Clone the repository

bash
git clone https://github.com/yourusername/webtalk.git
cd webtalk
Create virtual environment

bash
python -m venv env
# On Windows:
env\Scripts\activate
# On macOS/Linux:
source env/bin/activate
Install dependencies

bash
pip install -r requirements.txt
Run migrations

bash
python manage.py migrate
Create superuser

bash
python manage.py createsuperuser
Run development server

bash
python manage.py runserver
Open your browser
Navigate to http://127.0.0.1:8000

📁 Project Structure
text
webtalk/
├── webtalk/                 # Django project settings
│   ├── settings.py          # Project configuration
│   ├── urls.py              # Main URL routing
│   └── wsgi.py              # WSGI configuration
├── social/                  # Main application
│   ├── models.py            # Database models
│   ├── views.py             # Application logic
│   ├── urls.py              # App URL routing
│   ├── templates/           # HTML templates
│   └── static/              # Static files
├── auth/                    # Authentication app
│   └── templates/           # Auth templates
├── media/                   # Uploaded files
├── db.sqlite3               # Database (development)
├── requirements.txt         # Python dependencies
└── manage.py               # Django management script
🏗️ Technology Stack
Backend: Django 4.2.8

Frontend: Bootstrap 5, HTML5, CSS3

Database: SQLite (development)

Authentication: Django Auth System

Image Processing: Pillow

🌟 Key Features
User System
Complete registration and authentication flow

Profile management

Secure password handling

Social Features
Create and share posts with rich content

Like and comment on friends' posts

Interactive user engagement

Friendship System
Send and receive friend requests

Manage friend lists

Control over connections

Content Discovery
Search for other users

Browse user profiles

Explore content through news feed

🔧 Customization
The modular structure makes it easy to add new features:

Add new models in social/models.py

Create views in social/views.py

Update URLs in social/urls.py

Add templates in social/templates/

📈 Future Enhancements
Real-time notifications

Direct messaging system

Post sharing functionality

Hashtag support

Advanced search filters

Email notifications

API endpoints with Django REST Framework

🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

Fork the project

Create your feature branch (git checkout -b feature/AmazingFeature)

Commit your changes (git commit -m 'Add some AmazingFeature')

Push to the branch (git push origin feature/AmazingFeature)

Open a Pull Request

📄 License
This project is licensed under the MIT License.

👨‍💻 Developer
Your Name

GitHub: @yourusername

⭐ Star this repo if you found it helpful!