# IRMS API Documentation

## Authentication

All API endpoints require authentication. Use Django's built-in authentication or token-based authentication.

### Getting a Token (for API access)

Add `rest_framework.authtoken` to INSTALLED_APPS and run:
```bash
python manage.py migrate
python manage.py drf_create_token <username>
```

Use the token in headers:
```
Authorization: Token YOUR_TOKEN_HERE
```

## Base URL

```
http://localhost:8000/api/
```

## Incidents API

### List Incidents
```http
GET /api/incidents/incidents/
```

Query Parameters:
- `severity`: Filter by severity (critical, high, medium, low)
- `status`: Filter by status
- `category`: Filter by category
- `search`: Search in title and description
- `ordering`: Order by field (e.g., `-created_at`)

Response:
```json
{
  "count": 100,
  "next": "http://localhost:8000/api/incidents/incidents/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "incident_id": "INC-20250115-001",
      "title": "Ransomware Infection",
      "severity": "critical",
      "status": "investigating",
      "created_at": "2025-01-15T08:30:00Z"
    }
  ]
}
```

### Create Incident
```http
POST /api/incidents/incidents/
Content-Type: application/json

{
  "title": "Suspicious Network Activity",
  "description": "Unusual outbound traffic detected",
  "category": "network_intrusion",
  "severity": "high",
  "affected_systems": "Web Server 01",
  "source_ip": "192.168.1.100"
}
```

### Get Incident Details
```http
GET /api/incidents/incidents/{id}/
```

### Update Incident
```http
PUT /api/incidents/incidents/{id}/
PATCH /api/incidents/incidents/{id}/

{
  "status": "containment",
  "assigned_to": 2
}
```

### Assign Incident
```http
POST /api/incidents/incidents/{id}/assign/

{
  "user_id": 3
}
```

### Escalate Incident
```http
POST /api/incidents/incidents/{id}/escalate/
```

### Close Incident
```http
POST /api/incidents/incidents/{id}/close/
```

### Dashboard Statistics
```http
GET /api/incidents/incidents/dashboard_stats/
```

Response:
```json
{
  "total_incidents": 150,
  "open_incidents": 25,
  "critical_incidents": 5,
  "sla_breached": 2,
  "incidents_last_30_days": 45,
  "by_severity": {
    "critical": 10,
    "high": 30,
    "medium": 60,
    "low": 50
  }
}
```

## Playbooks API

### List Playbooks
```http
GET /api/playbooks/playbooks/
```

### Execute Playbook
```http
POST /api/playbooks/playbooks/{id}/execute/

{
  "incident_id": 1
}
```

Response:
```json
{
  "id": 1,
  "playbook": 2,
  "incident": 1,
  "status": "running",
  "total_steps": 8,
  "completed_steps": 0,
  "started_at": "2025-01-15T10:00:00Z"
}
```

### List Playbook Executions
```http
GET /api/playbooks/executions/?incident=1
```

### Approve Playbook Execution
```http
POST /api/playbooks/executions/{id}/approve/
```

### Cancel Playbook Execution
```http
POST /api/playbooks/executions/{id}/cancel/
```

## Evidence API

### List Evidence
```http
GET /api/evidence/evidence/?incident=1
```

### Add Evidence
```http
POST /api/evidence/evidence/
Content-Type: multipart/form-data

{
  "incident": 1,
  "name": "Malware Sample",
  "description": "Suspicious executable from infected system",
  "evidence_type": "file",
  "file": <binary_data>,
  "collected_from": "Workstation-01"
}
```

### Chain of Custody
```http
GET /api/evidence/chain-of-custody/?evidence=1
```

### Create Evidence Analysis
```http
POST /api/evidence/analysis/

{
  "evidence": 1,
  "analysis_type": "malware",
  "findings": "Trojan.Generic detected, connects to C2 server",
  "severity": "high",
  "tools_used": ["VirusTotal", "IDA Pro"]
}
```

## Timeline Events API

### List Timeline Events
```http
GET /api/incidents/timeline-events/?incident=1&ordering=event_time
```

### Create Timeline Event
```http
POST /api/incidents/timeline-events/

{
  "incident": 1,
  "event_time": "2025-01-15T08:15:00Z",
  "event_type": "Initial Compromise",
  "description": "Malicious email opened by user",
  "severity": "high",
  "source": "Email logs"
}
```

## Notifications API

### List Notifications
```http
GET /api/notifications/notifications/?incident=1
```

### Create Notification
```http
POST /api/notifications/notifications/

{
  "incident": 1,
  "template": 1,
  "recipient_email": "manager@example.com",
  "subject": "Critical Incident Alert",
  "body": "A critical incident has been detected...",
  "channel": "email",
  "priority": "high"
}
```

### Regulatory Notifications
```http
GET /api/notifications/regulatory/?incident=1

POST /api/notifications/regulatory/
{
  "incident": 1,
  "regulation_type": "gdpr",
  "authority_name": "Data Protection Authority",
  "deadline": "2025-01-17T08:00:00Z"
}
```

## Compliance API

### List Frameworks
```http
GET /api/compliance/frameworks/
```

### Create GDPR Assessment
```http
POST /api/compliance/gdpr-assessments/

{
  "incident": 1,
  "is_personal_data_breach": true,
  "breach_type": "confidentiality",
  "number_of_data_subjects": 5000,
  "risk_level": "high",
  "dpa_notification_required": true
}
```

### Create NIST Assessment
```http
POST /api/compliance/nist-assessments/

{
  "incident": 1,
  "functional_impact": "high",
  "information_impact": "privacy_breach",
  "recoverability": "supplemented"
}
```

### Incident Compliance Tracking
```http
GET /api/compliance/incident-compliance/?incident=1
```

## SIEM Integration API

### List SIEM Integrations
```http
GET /api/siem/integrations/
```

### Create SIEM Integration
```http
POST /api/siem/integrations/

{
  "name": "Splunk Production",
  "siem_type": "splunk",
  "host": "splunk.example.com",
  "port": 8089,
  "auth_type": "token",
  "token": "YOUR_SPLUNK_TOKEN"
}
```

### List SIEM Alerts
```http
GET /api/siem/alerts/?severity=critical&status=new
```

### Threat Intelligence
```http
GET /api/siem/threat-intel/?indicator_type=ip

POST /api/siem/threat-intel/
{
  "indicator_type": "ip",
  "value": "45.33.18.44",
  "severity": "high",
  "confidence": 85,
  "source": "AlienVault OTX",
  "first_seen": "2025-01-15T00:00:00Z",
  "last_seen": "2025-01-15T12:00:00Z"
}
```

## Reports API

### Post-Incident Reports
```http
GET /api/reports/post-incident/?incident=1

POST /api/reports/post-incident/
{
  "incident": 1,
  "title": "Ransomware Incident - Post Incident Review",
  "executive_summary": "Summary of the incident...",
  "root_cause_analysis": "Initial vector was phishing email...",
  "lessons_learned": "Key takeaways..."
}
```

### Dashboards
```http
GET /api/reports/dashboards/?dashboard_type=analyst

POST /api/reports/dashboards/
{
  "name": "Security Analyst Dashboard",
  "dashboard_type": "analyst",
  "widgets": ["incident_list", "metrics", "timeline"]
}
```

### Metric Snapshots
```http
GET /api/reports/metrics/?snapshot_type=daily&snapshot_date__gte=2025-01-01
```

## Error Responses

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

## Pagination

All list endpoints support pagination:

```
GET /api/incidents/incidents/?page=2&page_size=50
```

## Filtering

Most endpoints support filtering:

```
GET /api/incidents/incidents/?severity=critical&status=new&created_at__gte=2025-01-01
```

## Ordering

Order results using the `ordering` parameter:

```
GET /api/incidents/incidents/?ordering=-created_at
GET /api/incidents/incidents/?ordering=severity,-created_at
```

## Bulk Operations

Some endpoints support bulk operations. Check the specific endpoint documentation.

## Rate Limiting

API rate limiting is not enabled by default. Consider implementing rate limiting in production.

## Webhooks

Configure webhooks for incident notifications:

```http
POST /api/notifications/rules/

{
  "name": "Critical Incident Webhook",
  "trigger_on_creation": true,
  "severity_filter": ["critical"],
  "use_webhook": true,
  "webhook_url": "https://your-service.com/webhook"
}
```

## Examples

### Complete Incident Response Flow

1. **Create Incident**
```bash
curl -X POST http://localhost:8000/api/incidents/incidents/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Malware Detected",
    "severity": "high",
    "category": "malware",
    "description": "Trojan detected on workstation"
  }'
```

2. **Execute Playbook**
```bash
curl -X POST http://localhost:8000/api/playbooks/playbooks/1/execute/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{"incident_id": 1}'
```

3. **Add Evidence**
```bash
curl -X POST http://localhost:8000/api/evidence/evidence/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -F "incident=1" \
  -F "name=Malware Sample" \
  -F "evidence_type=file" \
  -F "file=@malware.exe"
```

4. **Create Timeline Event**
```bash
curl -X POST http://localhost:8000/api/incidents/timeline-events/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "incident": 1,
    "event_time": "2025-01-15T10:00:00Z",
    "event_type": "Containment",
    "description": "Infected system isolated"
  }'
```

5. **Close Incident**
```bash
curl -X POST http://localhost:8000/api/incidents/incidents/1/close/ \
  -H "Authorization: Token YOUR_TOKEN"
```
