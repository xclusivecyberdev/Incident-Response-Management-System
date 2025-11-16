#!/bin/bash

# IRMS Setup Script
echo "🛡️  Setting up Incident Response Management System..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env file with your configuration"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p media/evidence logs static

# PostgreSQL setup (optional - user must have PostgreSQL installed)
read -p "Do you want to create the PostgreSQL database? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating PostgreSQL database..."
    createdb irms_db 2>/dev/null || echo "Database might already exist"
    createuser irms_user 2>/dev/null || echo "User might already exist"
    psql -c "ALTER USER irms_user WITH PASSWORD 'irms_password';" 2>/dev/null
    psql -c "GRANT ALL PRIVILEGES ON DATABASE irms_db TO irms_user;" 2>/dev/null
fi

# Run migrations
echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
read -p "Do you want to create a superuser? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

# Load sample data
read -p "Do you want to load sample data? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Loading sample data..."
    python manage.py loaddata fixtures/sample_playbooks.json 2>/dev/null || echo "Sample playbooks not loaded"
    python manage.py loaddata fixtures/sample_scenarios.json 2>/dev/null || echo "Sample scenarios not loaded"
fi

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the development server:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Start Django: python manage.py runserver"
echo "  3. Start Celery (new terminal): celery -A irms worker -l info"
echo "  4. Start Celery Beat (new terminal): celery -A irms beat -l info"
echo ""
echo "Access the application at: http://localhost:8000"
echo "Admin panel: http://localhost:8000/admin"
echo "API: http://localhost:8000/api/"
echo ""
