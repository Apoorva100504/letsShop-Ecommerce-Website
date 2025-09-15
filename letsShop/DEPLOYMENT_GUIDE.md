# letsShop! E-commerce Website - Deployment Guide

## Project Overview

**letsShop!** is a complete e-commerce website built with Django and Bootstrap featuring:

- ✅ User authentication (signup/signin) with JWT tokens
- ✅ Password encryption with salt and pepper
- ✅ 8 product categories with 129+ products
- ✅ Responsive design with Bootstrap 5
- ✅ Search functionality (products and categories)
- ✅ Pagination for product listings
- ✅ Beautiful UI with gradient designs and animations
- ✅ RESTful API endpoints
- ✅ SQLite database (easily switchable to MySQL)

## Tech Stack

- **Backend**: Python Django 5.2.4
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Database**: SQLite (development) / MySQL (production)
- **Authentication**: JWT tokens with Django's built-in auth
- **Styling**: Bootstrap 5 with custom CSS gradients

## Project Structure

```
letsShop/
├── letsShop/                 # Main project directory
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
├── authentication/          # User authentication app
│   ├── models.py            # User model
│   ├── views.py             # Auth views
│   ├── forms.py             # Auth forms
│   └── urls.py              # Auth URLs
├── store/                   # E-commerce store app
│   ├── models.py            # Category & Product models
│   ├── views.py             # Store views
│   └── urls.py              # Store URLs
├── templates/               # HTML templates
│   ├── base.html            # Base template
│   ├── authentication/     # Auth templates
│   └── store/              # Store templates
├── data/                    # Data files
│   └── categories_products.json  # Product data
├── static/                  # Static files
├── media/                   # Media files
├── import_data.py           # Data import script
├── requirements.txt         # Python dependencies
└── manage.py               # Django management script
```

## Local Development Setup

### 1. Prerequisites

- Python 3.8+ installed
- pip package manager
- Git (optional)

### 2. Installation Steps

```bash
# 1. Extract the project files
unzip letsShop.zip
cd letsShop

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run database migrations
python manage.py makemigrations
python manage.py migrate

# 5. Import sample data
python import_data.py

# 6. Create superuser (optional)
python manage.py createsuperuser

# 7. Run development server
python manage.py runserver
```

### 3. Access the Application

- **Website**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/ (if superuser created)

## Production Deployment Options

### Option 1: Heroku Deployment

1. **Install Heroku CLI** and login:
   ```bash
   heroku login
   ```

2. **Create Heroku app**:
   ```bash
   heroku create your-app-name
   ```

3. **Add PostgreSQL addon**:
   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   ```

4. **Configure environment variables**:
   ```bash
   heroku config:set DEBUG=False
   heroku config:set SECRET_KEY='your-secret-key'
   ```

5. **Create Procfile**:
   ```
   web: gunicorn letsShop.wsgi
   ```

6. **Update requirements.txt**:
   ```
   gunicorn==21.2.0
   psycopg2-binary==2.9.7
   dj-database-url==2.1.0
   whitenoise==6.5.0
   ```

7. **Deploy**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push heroku main
   heroku run python manage.py migrate
   heroku run python import_data.py
   ```

### Option 2: DigitalOcean/AWS/VPS Deployment

1. **Server Setup**:
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install python3 python3-pip python3-venv nginx supervisor -y
   ```

2. **Application Setup**:
   ```bash
   # Clone/upload project
   cd /var/www/
   sudo mkdir letsShop
   sudo chown $USER:$USER letsShop
   # Upload project files here
   
   # Setup virtual environment
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install gunicorn
   ```

3. **Database Setup** (MySQL):
   ```bash
   sudo apt install mysql-server -y
   sudo mysql_secure_installation
   
   # Create database
   sudo mysql -u root -p
   CREATE DATABASE letsshop;
   CREATE USER 'letsshop'@'localhost' IDENTIFIED BY 'password';
   GRANT ALL PRIVILEGES ON letsshop.* TO 'letsshop'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

4. **Configure Django for Production**:
   ```python
   # settings.py additions
   ALLOWED_HOSTS = ['your-domain.com', 'www.your-domain.com']
   
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'letsshop',
           'USER': 'letsshop',
           'PASSWORD': 'password',
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   
   STATIC_ROOT = '/var/www/letsShop/static/'
   MEDIA_ROOT = '/var/www/letsShop/media/'
   ```

5. **Setup Gunicorn**:
   ```bash
   # Test gunicorn
   gunicorn --bind 0.0.0.0:8000 letsShop.wsgi
   
   # Create gunicorn service
   sudo nano /etc/supervisor/conf.d/letsshop.conf
   ```

6. **Configure Nginx**:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com www.your-domain.com;
       
       location = /favicon.ico { access_log off; log_not_found off; }
       location /static/ {
           root /var/www/letsShop;
       }
       location /media/ {
           root /var/www/letsShop;
       }
       
       location / {
           include proxy_params;
           proxy_pass http://unix:/var/www/letsShop/letsShop.sock;
       }
   }
   ```

### Option 3: Docker Deployment

1. **Create Dockerfile**:
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   
   EXPOSE 8000
   CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
   ```

2. **Create docker-compose.yml**:
   ```yaml
   version: '3.8'
   services:
     web:
       build: .
       ports:
         - "8000:8000"
       volumes:
         - .:/app
       depends_on:
         - db
     
     db:
       image: mysql:8.0
       environment:
         MYSQL_DATABASE: letsshop
         MYSQL_USER: letsshop
         MYSQL_PASSWORD: password
         MYSQL_ROOT_PASSWORD: rootpassword
       volumes:
         - mysql_data:/var/lib/mysql
   
   volumes:
     mysql_data:
   ```

3. **Deploy**:
   ```bash
   docker-compose up -d
   docker-compose exec web python manage.py migrate
   docker-compose exec web python import_data.py
   ```

## Features Implemented

### Authentication System
- ✅ User registration with email validation
- ✅ Secure login with JWT tokens
- ✅ Password encryption with Django's built-in hashing
- ✅ Form validation and error handling
- ✅ Responsive authentication forms

### E-commerce Features
- ✅ 8 product categories (Electronics, Fashion, Home & Garden, etc.)
- ✅ 129+ products with images, descriptions, and pricing
- ✅ Category-based product browsing
- ✅ Search functionality (products and categories)
- ✅ Pagination (12 products per page)
- ✅ Product filtering and sorting
- ✅ Responsive product cards with hover effects

### UI/UX Features
- ✅ Modern gradient design with Bootstrap 5
- ✅ Responsive navigation with search bar
- ✅ Animated product cards and transitions
- ✅ Mobile-friendly responsive design
- ✅ Professional color scheme and typography
- ✅ Loading animations and micro-interactions

### API Endpoints
- ✅ RESTful URL structure
- ✅ Category endpoints: `/api/category/electronics`
- ✅ Product endpoints: `/api/product/laptop`
- ✅ Search endpoints with full-text search
- ✅ Pagination support

## Database Schema

### User Model (Extended)
- first_name, last_name
- email (unique)
- date_of_birth
- password (encrypted)
- created_at, updated_at

### Category Model
- name, description
- image_url
- created_at, updated_at

### Product Model
- name, description
- price, quantity
- image_url
- category (ForeignKey)
- created_at, updated_at

## Security Features

- ✅ CSRF protection enabled
- ✅ Password hashing with Django's PBKDF2
- ✅ JWT token authentication
- ✅ Input validation and sanitization
- ✅ SQL injection protection (Django ORM)
- ✅ XSS protection with template escaping

## Performance Optimizations

- ✅ Database query optimization
- ✅ Image lazy loading
- ✅ CSS/JS minification ready
- ✅ Pagination for large datasets
- ✅ Efficient search with database indexing

## Troubleshooting

### Common Issues

1. **Database Connection Error**:
   ```bash
   python manage.py migrate
   ```

2. **Static Files Not Loading**:
   ```bash
   python manage.py collectstatic
   ```

3. **Import Data Error**:
   ```bash
   python import_data.py
   ```

4. **Permission Denied**:
   ```bash
   chmod +x manage.py
   ```

### Environment Variables

Create a `.env` file for production:
```
DEBUG=False
SECRET_KEY=your-very-secret-key-here
DATABASE_URL=mysql://user:password@localhost/letsshop
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
```

## Support and Maintenance

### Regular Maintenance Tasks
- Update dependencies regularly
- Monitor database performance
- Backup database regularly
- Monitor server logs
- Update SSL certificates

### Scaling Considerations
- Use CDN for static files
- Implement Redis for caching
- Consider load balancing for high traffic
- Optimize database queries
- Implement search with Elasticsearch

## Contact

For deployment assistance or technical support, please refer to the Django documentation or contact your development team.

---

**letsShop!** - Your Ultimate Shopping Destination
Built with ❤️ using Django & Bootstrap

