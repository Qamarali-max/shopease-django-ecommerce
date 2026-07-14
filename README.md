# ShopEase — Full-Stack Django E-Commerce Platform

A complete e-commerce web application built with **Python, Django, MySQL (or SQLite for local dev), Bootstrap 5, HTML/CSS/JavaScript**.

## Features

- **Accounts**: registration, login/logout, forgot/reset password, change password, profile editing, saved addresses
- **Catalog**: categories, brands, products with multiple images, SKU, stock, discounts, search, filters (category/brand/price), sorting (price/newest/popularity), pagination
- **Product detail**: gallery, ratings & reviews (add/edit/delete, average rating), similar products, recently viewed
- **Cart**: add/update/remove items, subtotal/total, coupon codes
- **Wishlist**: add/remove, move to cart
- **Checkout**: shipping address form, order summary, Cash on Delivery / Card / UPI (dummy) payment
- **Orders**: order history, status tracking (pending → confirmed → packed → shipped → out for delivery → delivered), cancel order, printable invoice
- **Admin dashboard** at `/dashboard/`: users/products/orders/revenue counters, recent orders, low-stock alerts (plus the full Django admin at `/admin/` for CRUD on every model)
- **Contact page** with a working contact form, and a newsletter signup on every page
- Responsive Bootstrap 5 UI (desktop, tablet, mobile), CSRF protection, Django's built-in password hashing & auth, ORM-parameterized queries (no raw SQL / SQL injection surface), template auto-escaping (XSS protection)

## Tech Stack

- Backend: Python 3.11+, Django 5.1
- Database: MySQL 8 (production) or SQLite (default, zero-config local dev)
- Frontend: Bootstrap 5, Bootstrap Icons, vanilla JS
- Images: Pillow

## Project Structure

```
ecommerce_project/   # Django settings, root urls
accounts/            # custom user model, auth, addresses
products/            # categories, brands, products, images, reviews, wishlist, coupons
cart_app/            # cart & cart items
orders/              # checkout, orders, order items, payments
core/                # home page, contact, newsletter, admin dashboard
templates/           # all HTML templates (base.html + per-app folders)
static/css, static/js  # styling & interactivity
media/                  # uploaded product/category/avatar images (created at runtime)
```

## 1. Local Setup (SQLite — fastest way to try it out)

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env              # defaults to SQLite, no DB server needed

python manage.py migrate
python manage.py seed_data        # creates sample products + a superuser (admin / Admin@12345)
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**. Admin dashboard: **/dashboard/** (log in as `admin`). Django admin: **/admin/**.

> `mysqlclient` in requirements.txt needs MySQL client dev headers to build. If you only want to try the app locally without MySQL installed, remove `mysqlclient` from requirements.txt before installing, or install it — pip will simply fail to build it if the headers are missing and you're not using MySQL yet.

## 2. Switching to MySQL (production-style setup)

1. Install and start MySQL locally (or point at a hosted instance).
2. Create the database:
   ```sql
   CREATE DATABASE ecommerce_db CHARACTER SET utf8mb4;
   CREATE USER 'shopease'@'localhost' IDENTIFIED BY 'your-password';
   GRANT ALL PRIVILEGES ON ecommerce_db.* TO 'shopease'@'localhost';
   FLUSH PRIVILEGES;
   ```
3. In `.env`, set:
   ```
   DB_ENGINE=mysql
   DB_NAME=ecommerce_db
   DB_USER=shopease
   DB_PASSWORD=your-password
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
4. **Windows**: install MySQL via the MySQL Installer, then `pip install mysqlclient` (may need "Microsoft C++ Build Tools" if no wheel is available for your Python version — alternatively `pip install PyMySQL` and add `import pymysql; pymysql.install_as_MySQLdb()` to `ecommerce_project/__init__.py`).
   **Linux (Debian/Ubuntu)**: `sudo apt install default-libmysqlclient-dev build-essential pkg-config` before `pip install mysqlclient`.
5. Run migrations and seed data again against the new database:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py seed_data
   ```

## 3. Deployment Checklist

- Set `DJANGO_DEBUG=False` and a strong random `DJANGO_SECRET_KEY` in `.env`
- Set `DJANGO_ALLOWED_HOSTS` to your real domain(s)
- Set `SECURE_COOKIES=True` once served over HTTPS
- Configure real SMTP credentials (`EMAIL_*`) for password-reset and order emails
- `python manage.py collectstatic` and serve `staticfiles/` via your web server or a CDN
- Serve `media/` (user-uploaded product images) via your web server or object storage (S3, etc.) in production
- Run behind Gunicorn/uWSGI + Nginx (or your platform's WSGI equivalent), not `runserver`

## Default Seeded Login

- Superuser: `admin` / `Admin@12345` (**change this immediately in any real deployment**)
- Sample coupons: `WELCOME10` (10% off), `SAVE500` (15% off orders above ₹2000)

## Notes

- Payments (Card/UPI) are **dummy/simulated** — no real payment gateway is integrated. Wire in Razorpay/Stripe/etc. in `orders/views.py::checkout_view` for production use.
- Email sending defaults to the console backend (prints to terminal) so you can test password reset and order flows without an SMTP account.
