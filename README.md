# Incident Response Management System (IRMS)

A comprehensive Django-based platform for managing security incidents, automating response procedures, and ensuring compliance with GDPR, NIST, and other regulatory frameworks.

## Features

### Core Features
- **Incident Ticket Creation & Tracking**: Complete lifecycle management of security incidents from detection to resolution
- **Automated Playbook Execution**: Define and execute response playbooks with automated and manual steps
- **Evidence Collection & Preservation**: Chain of custody tracking, cryptographic hashing, and forensic evidence management
- **Timeline Reconstruction**: Build detailed incident timelines from multiple data sources
- **Stakeholder Notification System**: Automated notifications via email, SMS, and webhooks
- **Post-Incident Reporting**: Generate comprehensive PIR (Post-Incident Review) reports
- **SIEM Integration**: Connect with Splunk, ELK, QRadar, Sentinel, and other SIEM platforms
- **Role-Based Dashboards**: Customized views for Analysts, Managers, and Executives
- **Compliance Tracking**: Built-in support for GDPR, NIST CSF, NIST 800-61, and other frameworks

### Advanced Features
- SLA management and breach tracking
- Threat intelligence integration
- Multi-level escalation workflows
- Evidence analysis and reporting
- Regulatory notification management
- Metrics and KPI tracking
- Scheduled automated reports
- RESTful API for external integrations

## Technology Stack

- **Backend**: Django 4.2.7
- **Database**: PostgreSQL
- **API**: Django REST Framework
- **Task Queue**: Celery with Redis
- **Authentication**: Django built-in + django-guardian for object-level permissions
- **Reporting**: ReportLab, Pandas

## Installation

### Prerequisites
- Python 3.10+
- PostgreSQL 12+
- Redis 6+ (for Celery)

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd Incident-Response-Management-System
```

2. **Create and activate virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Set up PostgreSQL database**
```bash
# Create database and user
createdb irms_db
createuser irms_user
# Grant privileges
psql -c "GRANT ALL PRIVILEGES ON DATABASE irms_db TO irms_user;"
```

6. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

7. **Create superuser**
```bash
python manage.py createsuperuser
```

8. **Load sample data (optional)**
```bash
python manage.py loaddata fixtures/sample_playbooks.json
python manage.py loaddata fixtures/sample_scenarios.json
```

9. **Create necessary directories**
```bash
mkdir -p media/evidence logs static
```

10. **Collect static files**
```bash
python manage.py collectstatic --noinput
```

11. **Run development server**
```bash
python manage.py runserver
```

12. **Start Celery worker (in separate terminal)**
```bash
celery -A irms worker -l info
```

13. **Start Celery Beat (in separate terminal)**
```bash
celery -A irms beat -l info
```

## Configuration

### Environment Variables

Key environment variables in `.env`:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=irms_db
DB_USER=irms_user
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-password

# IRMS Settings
EVIDENCE_RETENTION_DAYS=365
INCIDENT_SLA_CRITICAL=4  # hours
INCIDENT_SLA_HIGH=24
INCIDENT_SLA_MEDIUM=72
INCIDENT_SLA_LOW=168
```

## Usage

### Accessing the Platform

- **Web Interface**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
- **API Root**: http://localhost:8000/api/
- **API Documentation**: Available through Django REST Framework's browsable API

### Creating Your First Incident

1. Navigate to http://localhost:8000/admin
2. Go to Incidents → Add Incident
3. Fill in the required fields:
   - Title and description
   - Severity level (Critical/High/Medium/Low)
   - Category (Malware/Phishing/Data Breach, etc.)
   - Affected systems and impact
4. Assign to a team member
5. Track progress through status updates

### Using Playbooks

1. Create a playbook in Admin → Playbooks → Add Playbook
2. Define playbook steps with automated or manual actions
3. Execute playbook for an incident via API:

```bash
curl -X POST http://localhost:8000/api/playbooks/playbooks/1/execute/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"incident_id": 1}'
```

### Collecting Evidence

1. Go to Evidence → Add Evidence
2. Upload files or enter evidence details
3. System automatically calculates cryptographic hashes
4. Track chain of custody for all evidence transfers

### SIEM Integration

1. Add SIEM integration in Admin → SIEM Integration
2. Configure connection details (host, port, credentials)
3. Create saved queries for common investigations
4. Execute queries against SIEM for incident investigations

## API Endpoints

### Incidents API
- `GET /api/incidents/incidents/` - List all incidents
- `POST /api/incidents/incidents/` - Create new incident
- `GET /api/incidents/incidents/{id}/` - Get incident details
- `PUT /api/incidents/incidents/{id}/` - Update incident
- `POST /api/incidents/incidents/{id}/assign/` - Assign incident
- `POST /api/incidents/incidents/{id}/escalate/` - Escalate incident
- `POST /api/incidents/incidents/{id}/close/` - Close incident
- `GET /api/incidents/incidents/dashboard_stats/` - Get dashboard statistics

### Playbooks API
- `GET /api/playbooks/playbooks/` - List playbooks
- `POST /api/playbooks/playbooks/{id}/execute/` - Execute playbook
- `GET /api/playbooks/executions/` - List playbook executions
- `POST /api/playbooks/executions/{id}/approve/` - Approve execution

### Evidence API
- `GET /api/evidence/evidence/` - List evidence
- `POST /api/evidence/evidence/` - Add evidence
- `GET /api/evidence/chain-of-custody/` - Chain of custody records
- `POST /api/evidence/analysis/` - Create evidence analysis

### Compliance API
- `GET /api/compliance/frameworks/` - List compliance frameworks
- `POST /api/compliance/gdpr-assessments/` - Create GDPR assessment
- `POST /api/compliance/nist-assessments/` - Create NIST assessment
- `GET /api/compliance/reports/` - Compliance reports

### Reports API
- `GET /api/reports/post-incident/` - Post-incident reports
- `GET /api/reports/dashboards/` - User dashboards
- `GET /api/reports/metrics/` - Metric snapshots

## Sample Incident Scenarios

The system includes 5 pre-configured incident scenarios:

1. **Ransomware Infection** - Critical severity ransomware attack on finance department
2. **Phishing Campaign** - Credential phishing targeting executives
3. **Data Breach** - Unauthorized database access affecting 50K customers
4. **Insider Threat** - Employee data exfiltration
5. **Malware Infection** - Banking trojan from compromised website

## Sample Playbooks

Pre-configured response playbooks:

1. **Ransomware Response** - Comprehensive ransomware incident response
2. **Phishing Email Response** - Quick phishing investigation and remediation
3. **Data Breach Response** - GDPR-compliant breach response
4. **DDoS Mitigation** - Automated DDoS attack mitigation

## Compliance Frameworks

### GDPR Support
- Personal data breach assessment
- 72-hour notification tracking
- Data subject notification management
- Data protection authority reporting
- Article 33 and 34 compliance

### NIST Support
- NIST Cybersecurity Framework mapping
- NIST SP 800-61 incident handling phases
- Functional and information impact categorization
- Recoverability assessment

## Role-Based Access

The system supports three primary roles:

1. **Security Analyst**
   - View and manage incidents
   - Collect and analyze evidence
   - Execute playbooks
   - Create timeline events

2. **Incident Manager**
   - All analyst permissions
   - Assign incidents
   - Escalate incidents
   - Approve playbook executions
   - Manage stakeholders

3. **Executive**
   - View executive dashboard
   - Access high-level metrics
   - Review post-incident reports
   - Compliance overview

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Creating Custom Playbooks

```python
from playbooks.models import Playbook, PlaybookStep

playbook = Playbook.objects.create(
    name="Custom Response Playbook",
    description="Your custom playbook description",
    category="custom",
    is_active=True
)

PlaybookStep.objects.create(
    playbook=playbook,
    step_number=1,
    name="Initial Assessment",
    description="Assess the incident scope",
    step_type="manual",
    required=True
)
```

## Production Deployment

### Using Gunicorn
```bash
gunicorn irms.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Using Docker (Optional)
```bash
# Create Dockerfile
docker build -t irms:latest .
docker-compose up -d
```

### Security Considerations

1. **Change SECRET_KEY** in production
2. **Set DEBUG=False** in production
3. **Use HTTPS** for all communications
4. **Encrypt sensitive data** (passwords, API keys)
5. **Regular backups** of database and evidence files
6. **Implement rate limiting** on API endpoints
7. **Enable audit logging** for all critical operations
8. **Use strong authentication** (2FA recommended)

## Monitoring & Logging

Logs are stored in `logs/irms.log`. Key events logged:

- Incident creation and updates
- Playbook executions
- Evidence collection
- User authentication
- API access
- Compliance actions

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify database exists
psql -l | grep irms_db
```

### Celery Not Processing Tasks
```bash
# Check Redis is running
redis-cli ping

# Restart Celery worker
celery -A irms worker --purge -l info
```

### Static Files Not Loading
```bash
python manage.py collectstatic --clear --noinput
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue in the GitHub repository
- Contact: security-team@example.com

## Roadmap

- [ ] Integration with ticketing systems (Jira, ServiceNow)
- [ ] Machine learning for incident classification
- [ ] Enhanced threat intelligence correlation
- [ ] Mobile application
- [ ] Advanced analytics and dashboards
- [ ] SOAR (Security Orchestration, Automation and Response) capabilities
- [ ] Multi-tenancy support
- [ ] Cloud deployment templates (AWS, Azure, GCP)

## Acknowledgments

Built with Django, PostgreSQL, and other open-source technologies.
Compliance frameworks based on GDPR, NIST CSF, and NIST SP 800-61 guidelines.
