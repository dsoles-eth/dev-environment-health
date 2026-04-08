![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![GitHub Stars](https://img.shields.io/github/stars/owner/dev-environment-health?style=social)

# Dev Environment Health Checker

> A Python CLI tool designed to perform live diagnostics on your local development environment to ensure system stability and service availability.

**[dev-environment-health](https://pypi.org/project/dev-environment-health/)** is a robust command-line interface utility tailored for Developers and DevOps Engineers. It simplifies the process of validating your local setup by running a comprehensive suite of diagnostics. Whether you are troubleshooting connectivity issues or verifying disk space before a deployment, this tool provides instant, actionable insights into the health of your machine and running services.

## Features

- **Port Monitor**: Scans and reports on used and available local ports to prevent conflicts during service startup.
- **Service Status**: Checks the running state of key local services like databases, web servers, and containers.
- **System Metrics**: Gathers real-time CPU and memory usage statistics for the host machine.
- **Disk Usage**: Analyzes storage consumption on project volumes and temporary directories to prevent storage exhaustion.
- **Log Rotation Status**: Verifies if application logs are being rotated correctly to prevent disk fill.
- **Alerting Config**: Allows users to set threshold limits for metrics to trigger CLI warnings based on custom criteria.
- **HTML Report**: Generates a local HTML health report summarizing all diagnostic metrics for archival or sharing.

## Installation

The tool is available via PyPI. Ensure you have Python 3.8 or higher installed.

```bash
pip install dev-environment-health
```

Alternatively, you can install from source using git:

```bash
git clone https://github.com/owner/dev-environment-health.git
cd dev-environment-health
pip install -e .
```

## Quick Start

Run the health checker to generate a basic terminal summary of your system's current state.

```bash
$ dev-environment-health --health-check
[SUCCESS] Connection Test Passed
[INFO]  Checking Ports (8000, 3306, 5432)
[WARNING] Port 3306 is in use by MySQL
[INFO]  CPU Usage: 12% | Memory Usage: 45%
[INFO]  Disk Usage: 450GB / 1TB Available
[SUCCESS] Log Rotation Configured
[OK] Environment Health: PASS
```

## Usage

The CLI provides various subcommands and options to customize diagnostic checks.

### Generate an HTML Report
Save the health check results to an HTML file for reporting or documentation.

```bash
dev-environment-health --output-report --output-file health-report.html
```

### Configure Custom Alerting
Set specific thresholds for CPU or memory usage to trigger warnings.

```bash
dev-environment-health --cpu-threshold 80 --memory-threshold 90
```

### Check Specific Ports
Monitor only specific ports required for your project.

```bash
dev-environment-health --ports 8080,9000,3000
```

### View Service Dependencies
Check if essential services are responding.

```bash
dev-environment-health --services mysql redis docker
```

## Architecture

The project is modular, utilizing the following key components to deliver diagnostics:

| Module | Responsibility |
| :--- | :--- |
| **Port Monitor** | Utilizes `socket` to scan local port availability and conflicts. |
| **Service Status** | Verifies connectivity to local services via `requests` and system processes. |
| **System Metrics