
# Pulse – Mock Audio Calling Application

## Project Overview
Pulse is a mock paid audio-calling application developed as part of the Mobile + Backend Engineer assessment for Saush Innovations Private Limited.

The application allows a caller to log in using OTP, manage wallet balance, top up money, and make a mock audio call to a listener named Asha.

Audio communication is mocked. No real audio or WebRTC provider is integrated.

## Technology Stack

### Backend
- Python
- Django
- Django REST Framework
- SQLite
- Token Authentication

### Mobile
- React Native
- Expo
- JavaScript

## Features
- Mock OTP-based login
- Wallet balance management
- Mock wallet top-up
- Start a call with listener Asha
- Billing heartbeat every 15 seconds
- ₹1 charge per started minute
- Duplicate heartbeat protection
- Automatic call ending when wallet balance is insufficient
- Manual call ending

## Test Account

| Field | Value |
|---|---|
| Phone | +910000000001 |
| Listener | Asha |
| Initial balance | ₹0 |

OTP is generated for development testing and is not sent through SMS.

## Backend Setup

Open a terminal and navigate to the backend folder.

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\activate
```

Install dependencies:

```bash
pip install django djangorestframework django-cors-headers
```

Run migrations:

```bash
python manage.py migrate
```

Start the backend server:

```bash
python manage.py runserver
```

## Mobile Setup

Open another terminal and navigate to the mobile folder.

```bash
cd mobile
npm install
npm start
```

For browser testing, press `w` in the Expo terminal.

For Android testing, use Expo Go and configure the API URL to use your computer's local network IP address.

## Run Backend Tests

From the backend folder:

```bash
python manage.py test pulse
```

The project includes tests for:
1. Preventing duplicate charges for repeated heartbeats in the same billing minute.
2. Automatically ending a call when the wallet balance is insufficient.

## Billing Logic

The backend is the source of truth for wallet balance and billing.

- The first started minute is charged when a call begins.
- Each additional started minute costs ₹1.
- Repeated heartbeats do not charge twice for the same minute.
- A call ends automatically if the wallet cannot cover the next started minute.

## Project Structure

```text
Pulse/
├── backend/
│   ├── config/
│   └── pulse/
└── mobile/
    ├── App.js
    └── package.json
```

## Note

This is a mock audio-calling application created for assessment purposes. Real audio calling and payment gateway integration are not included.
