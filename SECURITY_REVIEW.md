# Secure Code Review – Vulnerable Login Script

**Reviewer:** Amanullah
**Date:** 15/05/2026
**Tool Used:** Bandit static analyzer

## Bandit Results
![Bandit Output](bandit_output.png)

Bandit found:
- 1 High severity issue
- 1 Medium severity issue  
- 1 Low severity issue

## Manual Findings

### 1. SQL Injection (High)
- **Location:** Line where f-string is used in query
- **Impact:** Attacker can bypass login
- **Fix:** Use parameterized queries

### 2. Debug Mode Enabled (Medium)
- **Location:** `app.run(debug=True)`
- **Impact:** Remote code execution risk
- **Fix:** Set `debug=False`

### 3. Hardcoded Secret Key (Low)
- **Location:** `app.secret_key = "hardcoded_secret_123"`
- **Impact:** Session forgery possible
- **Fix:** Use environment variables

## Remediated Code
See `secure_login.py`