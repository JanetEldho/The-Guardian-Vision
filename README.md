# Guardian Vision – Real-Time Safety Monitoring System

A Python-based safety monitoring prototype that detects distress gestures using computer vision and generates alerts.

## Overview

Guardian Vision is designed to identify potential distress signals through real-time webcam monitoring. It uses hand tracking and gesture recognition to identify predefined SOS gestures and record detected events.

The project combines computer vision with a backend application for alert storage and monitoring.

## Features

- Real-time hand tracking using MediaPipe.
- Finger state detection (open and closed).
- Sequence-based SOS gesture detection:
  - Open Palm → Thumb Tucked → Fist.
- Time-based gesture validation to reduce false positives.
- Event-based detection to avoid repeated alerts.
- Flask backend for receiving and storing alert information.
- SQLite database for maintaining alert records.
- Web dashboard for displaying alerts, timestamps and associated images.

## Architecture

Guardian Vision consists of two integrated components:

**1. Local Detection Component**
- Captures webcam input.
- Processes video frames using OpenCV.
- Tracks hand movements using MediaPipe.
- Identifies predefined SOS gestures through sequence-based detection.
- Sends detected events to the Flask backend through an HTTP POST request.

**2. Backend and Monitoring Component**
- Flask backend receives detection alerts through a REST API.
- SQLite stores alert details, timestamps and associated image references.
- A web dashboard displays recorded incidents.
- REST API endpoints allow alert submission and retrieval.

## Technology Stack

- Python
- OpenCV
- MediaPipe
- Flask
- SQLite
- HTML/CSS

## Project Structure

```text
Guardian-Vision/
├── app.py
├── detection.py
├── test.py
├── requirements.txt
├── README.md
├── screenshots/
└── Daily-log.md
```

## How to Run

### 1. Clone the repository

```bash
git clone <your-repository-link>
cd guardian-vision
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the detection component

```bash
python detection.py
```

### 6. Run the Flask backend

In a separate terminal:

```bash
python app.py
```

## Screenshots

Screenshots demonstrating the detection process and application dashboard are available in the `screenshots/` directory.

## Project Status

This project was developed as a prototype as part of an internship learning experience. Some components may require further integration and development.

## Future Enhancements

- Additional gesture recognition capabilities.
- Email and SMS alert integration.
- Cloud deployment and remote monitoring.
- Improved alert management and monitoring features.

## Disclaimer

Guardian Vision is a prototype developed for demonstration and learning purposes. It is not a certified safety or emergency-response device.