
# Security Policy

## Overview

DataDoc is an AI-powered scientific research application developed
for educational and non-commercial research purposes.

Security is an important part of the application architecture,
infrastructure configuration and development process.

## Supported Versions

Security reports are accepted for the latest version of DataDoc.

| Version | Support status |
|---------|----------------|
| Latest master branch | Supported |
| v1.0.0 | Reports accepted |
| Earlier development versions | Not supported |

## Reporting a Vulnerability

If you discover a security vulnerability, please report it privately.

Use GitHub's private vulnerability reporting feature if available,
or contact the repository owner through their GitHub profile:

[Alina Skultecka](https://github.com/AlinaSkultecka)

Please include:

- A description of the vulnerability.
- The affected application component.
- Steps required to reproduce the issue.
- Potential security impact.
- Suggested mitigation, if available.

Do not disclose sensitive vulnerabilities through public GitHub
issues before they have been reviewed.

As DataDoc is an independently maintained educational project,
response times and security updates cannot be guaranteed.

## Implemented Security Measures

DataDoc implements the following security mechanisms:

### Application Security

- Password hashing and credential verification.
- Database-backed authentication sessions.
- HTTP-only authentication cookies.
- Secure cookies in production environments.
- Role-based access control (RBAC).
- Login rate limiting.
- Trusted-origin validation and CORS configuration.
- Request validation and controlled error handling.

### Infrastructure Security

- Azure Key Vault for application secrets.
- Azure managed identities.
- Resource-scoped Azure RBAC permissions.
- Passwordless GitHub Actions authentication using OIDC.
- HTTPS ingress and IP-based access restrictions.
- Encrypted SQL database connections.
- Non-root backend container execution.
- Disabled Azure Container Registry administrator account.

### Development Security

- Automated backend and frontend testing.
- Terraform configuration validation.
- Separation of development and cloud environments.
- Exclusion of sensitive configuration from version control.
- Deployment restricted to successful CI executions.

## Sensitive Information

The following information must never be committed to the repository
or included in public security reports:

- API keys and access tokens.
- Database passwords.
- Authentication cookies and session tokens.
- Private environment configuration files.
- Terraform state and saved execution plans.
- Database backups.
- Personal or confidential research data.

Use synthetic data and mocked external services when reproducing
security issues whenever possible.

## Deployment Status

DataDoc was successfully deployed to Microsoft Azure and subsequently
decommissioned on 23 December 2026.

The repository retains the Terraform configuration, deployment
workflows and technical documentation for future redeployment.

The historical Azure endpoint should not be treated as an active
production service.

## Security Limitations

DataDoc is an educational research application and has not undergone
an independent professional security audit.

The application is not intended for clinical decision-making,
patient data processing or other security-critical operations.

Generated scientific answers must be independently verified against
their original sources.
