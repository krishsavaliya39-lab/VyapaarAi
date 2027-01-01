# VyapaarAi - AI Customer Support Desk

A Django web app where customers submit complaints and staff handle them.

## Features
- Complaint form with photos, ticket tracking and customer rating
- Category and sentiment prediction (TF-IDF + Logistic Regression)
- Priority using keyword rules and category
- AI reply draft using policy search + Google Gemini
- Damaged box check (MobileNetV2), a prototype: 68% on 103 test photos
- Separate admin and staff panels, work record, late tickets, CSV export

## Tech
Python, Django, SQLite, Pandas, scikit-learn, TensorFlow/Keras

## Run
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Set GEMINI_API_KEY for AI drafts. Complaint text is then sent to Google Gemini.

## Tests
    python manage.py test desk.test_flow

## Limitations
- ML models are trained on small or synthetic data.
- Replies are recorded in the app, not emailed.
- Staff make the final decision on photo checks.

Box dataset: Damaged Package Detection by IoT Project, Roboflow Universe, CC BY 4.0.

## Screenshots
![Complaint form](screenshots/form.png)
![Staff dashboard](screenshots/dashboard.png)
![Ticket](screenshots/ticket.png)
![Admin panel](screenshots/admin.png)
![Login](screenshots/login.png)
