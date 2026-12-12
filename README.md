# ShopEase - Django E-commerce Website

A Django-based e-commerce project with product listings, product details, a session-based shopping cart, user registration/login, and order processing.

## Features

- Browse products
- View product details
- Add, update, and remove cart items
- Register, log in, and log out
- Checkout and create orders
- Stock validation during checkout
- Django admin support

## Requirements

- Python 3.10 or later
- Django 6.1.4 (see `requirements.txt`)

## Run locally

1. Create and activate a virtual environment:

   **Windows**
   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

4. (Optional) Create an admin account:

   ```bash
   python manage.py createsuperuser
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

6. Open http://127.0.0.1:8000/ in your browser.

## Security notes

- Do not commit your virtual environment, local database, or `.env` file.
- Set `DJANGO_SECRET_KEY` to a unique secret for any deployed environment.
- Set `DJANGO_DEBUG=False` and configure `DJANGO_ALLOWED_HOSTS` before deployment.
- This project is prepared as a development/internship submission, not as a production deployment.

## Repository

Suggested repository name: `CodeAlpha_EcommerceStore`
