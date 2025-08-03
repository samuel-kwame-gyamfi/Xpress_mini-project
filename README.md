# 🚀 Xpress - Social Media Platform

A modern, feature-rich social media platform built with Django, inspired by X (formerly Twitter). Xpress provides a complete social networking experience with gamification, analytics, and interactive features.

## 📋 Table of Contents

- [Features](#-features)
- [Technology Stack](#-technology-stack)
- [Installation](#-installation)
- [Project Structure](#-project-structure)
- [Models & Database](#-models--database)
- [Views & URLs](#-views--urls)
- [Templates & UI](#-templates--ui)
- [Gamification System](#-gamification-system)
- [Analytics Dashboard](#-analytics-dashboard)
- [API Endpoints](#-api-endpoints)
- [Configuration](#-configuration)
- [Usage Guide](#-usage-guide)
- [Development](#-development)
- [Deployment](#-deployment)
- [Contributing](#-contributing)

## ✨ Features

### 🎯 Core Social Features
- **User Authentication**: Registration, login, logout, password reset
- **User Profiles**: Customizable profiles with bio, social links, and profile images
- **Posts (Meeps)**: Create, edit, delete, and share posts up to 200 characters
- **Comments & Replies**: Nested comment system with likes
- **Like System**: Like/unlike posts and comments
- **Share System**: Share posts with attribution
- **Follow System**: Follow/unfollow users
- **Search**: Search for users and posts
- **Hashtags**: Support for #hashtag functionality
- **Mentions**: Support for @username mentions

### 🎮 Gamification System
- **Level System**: Users gain levels based on XP earned
- **Experience Points**: Earn XP for various activities
- **Achievements**: 18 different achievements to unlock
- **Leaderboards**: Compare with other users
- **Activity Tracking**: Complete activity history
- **Progress Tracking**: Visual progress bars and statistics

### 📊 Analytics Dashboard
- **Content Analytics**: Detailed analytics for individual posts
- **Engagement Metrics**: Likes, comments, shares, views
- **User Statistics**: Comprehensive user activity stats
- **Performance Tracking**: Track post performance over time

### 🎨 User Interface
- **Dark Theme**: X-inspired dark theme design
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Interactive Elements**: Smooth animations and transitions
- **Modern UI**: Clean, intuitive interface
- **Accessibility**: Proper contrast and readable fonts

## 🛠 Technology Stack

### Backend
- **Django 5.2.4**: Web framework
- **Python 3.13**: Programming language
- **SQLite**: Database (can be changed to PostgreSQL/MySQL)
- **Pillow**: Image processing for profile pictures

### Frontend
- **Bootstrap 5**: CSS framework
- **Font Awesome**: Icon library
- **Chart.js**: Data visualization
- **JavaScript**: Interactive functionality

### Development Tools
- **Virtual Environment**: Python venv for dependency management
- **Django Admin**: Built-in admin interface
- **Management Commands**: Custom Django commands for data management

## 🚀 Installation

### Prerequisites
- Python 3.13 or higher
- pip (Python package installer)

### Step-by-Step Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Xpress/musker
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   python3 -m pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python3 manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python3 manage.py createsuperuser
   ```

6. **Populate initial data**
   ```bash
   python3 manage.py populate_achievements
   python3 manage.py create_user_levels
   python3 manage.py add_test_activity
   ```

7. **Run the development server**
   ```bash
   python3 manage.py runserver
   ```

8. **Access the application**
   - Main site: http://localhost:8000
   - Admin panel: http://localhost:8000/admin

## 📁 Project Structure

```
musker/
├── musker/                    # Main Django app
│   ├── __init__.py
│   ├── admin.py              # Admin interface configuration
│   ├── apps.py               # App configuration
│   ├── forms.py              # Django forms
│   ├── models.py             # Database models
│   ├── urls.py               # URL routing
│   ├── views.py              # View functions
│   ├── templatetags/         # Custom template filters
│   │   ├── __init__.py
│   │   └── gamification_filters.py
│   ├── management/           # Custom management commands
│   │   └── commands/
│   │       ├── populate_achievements.py
│   │       ├── create_user_levels.py
│   │       └── add_test_activity.py
│   ├── migrations/           # Database migrations
│   ├── static/               # Static files (CSS, JS, images)
│   └── templates/            # HTML templates
│       ├── base.html         # Base template
│       ├── home.html         # Home page
│       ├── profile.html      # User profile
│       ├── show_meep.html    # Individual post view
│       ├── gamification_dashboard.html
│       ├── analytics_dashboard.html
│       └── password/         # Password reset templates
├── social/                   # Django project settings
│   ├── __init__.py
│   ├── settings.py           # Project settings
│   ├── urls.py               # Main URL configuration
│   └── wsgi.py               # WSGI configuration
├── manage.py                 # Django management script
├── db.sqlite3               # SQLite database
└── requirements.txt          # Python dependencies
```

## 🗄 Models & Database

### Core Models

#### User (Django Built-in)
- Extended with Profile model
- Handles authentication and basic user data

#### Profile
```python
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    follows = models.ManyToManyField("self", related_name="followed_by")
    profile_image = models.ImageField(upload_to="images/")
    profile_bio = models.CharField(max_length=500)
    # Social media links
    homepage_link = models.CharField(max_length=100)
    facebook_link = models.CharField(max_length=100)
    instagram_link = models.CharField(max_length=100)
    linkedin_link = models.CharField(max_length=100)
```

#### Meep (Post)
```python
class Meep(models.Model):
    user = models.ForeignKey(User, related_name="meeps")
    body = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name="meep_like")
    
    def number_of_likes(self)
    def number_of_comments(self)
    def linkified_body(self)  # Handles @mentions and #hashtags
```

#### Comment
```python
class Comment(models.Model):
    meep = models.ForeignKey(Meep, related_name="comments")
    user = models.ForeignKey(User, related_name="user_comments")
    body = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name="comment_likes")
    parent = models.ForeignKey('self', null=True, blank=True)  # For replies
    
    def number_of_likes(self)
    def number_of_replies(self)
    def is_reply(self)
```

### Gamification Models

#### UserLevel
```python
class UserLevel(models.Model):
    user = models.OneToOneField(User, related_name='level')
    current_level = models.IntegerField(default=1)
    experience_points = models.IntegerField(default=0)
    total_points_earned = models.IntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)
    
    def add_experience(self, points)
    def get_level_progress(self)
```

#### Achievement
```python
class Achievement(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50)
    achievement_type = models.CharField(choices=ACHIEVEMENT_TYPES)
    requirement_value = models.IntegerField()
    points_reward = models.IntegerField(default=10)
    rarity = models.CharField(choices=RARITY_CHOICES)
```

#### UserActivity
```python
class UserActivity(models.Model):
    user = models.ForeignKey(User, related_name='activities')
    activity_type = models.CharField(choices=ACTIVITY_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict)
```

### Analytics Models

#### ContentAnalytics
```python
class ContentAnalytics(models.Model):
    meep = models.OneToOneField(Meep, related_name='analytics')
    views = models.IntegerField(default=0)
    unique_views = models.IntegerField(default=0)
    engagement_rate = models.FloatField(default=0.0)
    avg_time_on_post = models.FloatField(default=0.0)
    shares = models.IntegerField(default=0)
```

## 🔗 Views & URLs

### Core Views

#### Authentication Views
- `login_user()`: User login
- `logout_user()`: User logout
- `register_user()`: User registration
- `update_user()`: Profile update

#### Social Views
- `home()`: Main feed
- `profile()`: User profile display
- `follow()` / `unfollow()`: Follow system
- `meep_like()`: Like/unlike posts
- `comment_like()`: Like/unlike comments
- `share_meep()`: Share posts
- `search()`: Search functionality

#### Content Views
- `meep_show()`: Individual post view with comments
- `edit_meep()`: Edit posts
- `delete_meep()`: Delete posts
- `hashtag_feed()`: Hashtag-based feed

#### Gamification Views
- `gamification_dashboard()`: Main gamification interface
- `leaderboard()`: User leaderboards
- `analytics_dashboard()`: Analytics overview
- `content_analytics()`: Individual post analytics

### URL Patterns

```python
urlpatterns = [
    # Core URLs
    path('', views.home, name="home"),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    
    # Social URLs
    path('follow/<str:username>/', views.follow, name='follow'),
    path('unfollow/<str:username>/', views.unfollow, name='unfollow'),
    path('meep_like/<int:pk>/', views.meep_like, name="meep_like"),
    path('comment_like/<int:pk>/', views.comment_like, name="comment_like"),
    path('share_meep/<int:pk>/', views.share_meep, name="share_meep"),
    
    # Content URLs
    path('meep_show/<int:pk>/', views.meep_show, name="meep_show"),
    path('edit_meep/<int:pk>/', views.edit_meep, name="edit_meep"),
    path('delete_meep/<int:pk>/', views.delete_meep, name="delete_meep"),
    path('search/', views.search, name='search'),
    path('hashtag/<str:tag>/', views.hashtag_feed, name='hashtag_feed'),
    
    # Gamification URLs
    path('gamification/', views.gamification_dashboard, name='gamification_dashboard'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    
    # Analytics URLs
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    path('analytics/post/<int:pk>/', views.content_analytics, name='content_analytics'),
]
```

## 🎨 Templates & UI

### Template Structure

#### Base Template (`base.html`)
- Global CSS variables for X-inspired theme
- Navigation bar with user menu
- Responsive design framework
- Font Awesome icons integration

#### Key Templates
- `home.html`: Main feed with post creation and display
- `profile.html`: User profile with posts and stats
- `show_meep.html`: Individual post with comments and replies
- `gamification_dashboard.html`: Gamification interface
- `analytics_dashboard.html`: Analytics overview

### CSS Variables (Dark Theme)
```css
:root {
  --x-primary: #1DA1F2;
  --x-secondary: #14171A;
  --x-accent: #794BC4;
  --x-bg-primary: #15202B;
  --x-bg-secondary: #192734;
  --x-bg-card: #192734;
  --x-text-primary: #FFFFFF;
  --x-text-secondary: #8899A6;
  --x-border: #38444D;
}
```

## 🎮 Gamification System

### Experience Points (XP)
Users earn XP for various activities:
- **Post creation**: 10 XP
- **Comment**: 5 XP
- **Reply**: 3 XP
- **Like**: 2 XP
- **Comment like**: 1 XP
- **Follow**: 3 XP
- **Share**: 3 XP
- **Profile update**: 2 XP
- **Search**: 1 XP
- **Login**: 1 XP

### Level System
- Each level requires `level * 100` XP
- Level 1: 100 XP
- Level 2: 300 XP (100 + 200)
- Level 3: 600 XP (100 + 200 + 300)
- And so on...

### Achievements
18 different achievements across categories:
- **Posts**: First Post, Regular Poster, Content Creator, Social Media Guru
- **Likes**: First Like, Supportive User, Community Supporter
- **Comments**: First Comment, Active Commenter, Conversation Starter
- **Followers**: First Follower, Growing Audience, Influencer, Social Star, Celebrity Status
- **Following**: First Follow, Network Builder, Social Butterfly

### Activity Tracking
All user activities are logged with:
- Activity type
- Timestamp
- Metadata (post IDs, comment IDs, etc.)
- Used for gamification and analytics

## 📊 Analytics Dashboard

### User Analytics
- **Level progress**: Current level and XP progress
- **Activity history**: Recent activities with timestamps
- **Statistics**: Posts, likes, comments, followers count
- **Achievements**: Earned and available achievements

### Content Analytics
- **Engagement metrics**: Likes, comments, shares, views
- **Engagement rate**: (Likes + Comments) / Views
- **Performance tracking**: Post performance over time
- **Recent activity**: Recent likes and comments

### Leaderboards
- **Level leaderboard**: Top users by level and XP
- **Posts leaderboard**: Most active content creators
- **Engagement leaderboard**: Most engaged users

## 🔧 Configuration

### Django Settings (`social/settings.py`)

#### Database Configuration
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

#### Static Files Configuration
```python
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'musker' / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

#### Media Files Configuration
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

#### Installed Apps
```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'musker',
]
```

## 📖 Usage Guide

### For Users

#### Getting Started
1. **Register**: Create a new account
2. **Complete Profile**: Add bio, profile picture, and social links
3. **Start Posting**: Create your first meep
4. **Engage**: Like, comment, and share posts
5. **Follow**: Follow other users to build your network

#### Creating Content
- **Posts (Meeps)**: Up to 200 characters
- **Comments**: Reply to posts and other comments
- **Hashtags**: Use #hashtag for categorization
- **Mentions**: Use @username to mention users

#### Gamification
- **Earn XP**: Perform activities to gain experience points
- **Level Up**: Reach new levels for status
- **Unlock Achievements**: Complete requirements for achievements
- **Check Leaderboards**: Compare with other users

#### Analytics
- **View Stats**: Check your post performance
- **Track Progress**: Monitor engagement and growth
- **Analyze Content**: See which posts perform best

### For Administrators

#### Django Admin
- Access: http://localhost:8000/admin
- Manage users, posts, comments, and achievements
- View analytics and user activity
- Monitor system performance

#### Management Commands
```bash
# Populate achievements
python3 manage.py populate_achievements

# Create user levels for existing users
python3 manage.py create_user_levels

# Add test activity data
python3 manage.py add_test_activity

# Create superuser
python3 manage.py createsuperuser
```

## 🛠 Development

### Adding New Features

#### 1. Create Models
```python
# In models.py
class NewFeature(models.Model):
    # Define your model fields
    pass
```

#### 2. Create Migrations
```bash
python3 manage.py makemigrations
python3 manage.py migrate
```

#### 3. Create Views
```python
# In views.py
def new_feature_view(request):
    # Implement your view logic
    pass
```

#### 4. Add URLs
```python
# In urls.py
path('new-feature/', views.new_feature_view, name='new_feature'),
```

#### 5. Create Templates
```html
<!-- Create new template file -->
{% extends 'base.html' %}
{% block content %}
<!-- Your template content -->
{% endblock %}
```

### Custom Template Filters

#### Creating New Filters
```python
# In templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter
def custom_filter(value, arg):
    # Your filter logic
    return processed_value
```

#### Using Filters in Templates
```html
{% load custom_filters %}
{{ value|custom_filter:arg }}
```

### Management Commands

#### Creating New Commands
```python
# In management/commands/new_command.py
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Description of your command'

    def handle(self, *args, **options):
        # Your command logic
        pass
```

#### Running Commands
```bash
python3 manage.py new_command
```

## 🚀 Deployment

### Production Setup

#### 1. Environment Variables
```bash
export DEBUG=False
export SECRET_KEY='your-secret-key'
export ALLOWED_HOSTS='your-domain.com'
```

#### 2. Database Configuration
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

#### 3. Static Files
```bash
python3 manage.py collectstatic
```

#### 4. WSGI Configuration
```python
# wsgi.py
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'social.settings')
application = get_wsgi_application()
```

### Security Considerations
- Set `DEBUG=False` in production
- Use strong `SECRET_KEY`
- Configure `ALLOWED_HOSTS`
- Use HTTPS
- Set up proper database permissions
- Configure static file serving

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Comment complex logic

### Testing
```bash
# Run tests
python3 manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Django framework and community
- Bootstrap for UI components
- Font Awesome for icons
- Chart.js for data visualization
- X (Twitter) for design inspiration

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the code comments

---

**Xpress** - Express yourself freely and connect with people who matter! 🚀 