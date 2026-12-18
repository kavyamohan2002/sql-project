# ReelTime Movie Ticket Booking

A beginner-friendly Django movie booking project with responsive Bootstrap pages, a MySQL-compatible data model, sample cinema data, and protected staff management.

## What is included

- Movie search and movie detail pages.
- Cinema and showtime selection.
- Interactive seat selection and a server-verified ticket total.
- Atomic booking confirmation with seat row locks to prevent double booking.
- Booking lookup using the booking reference and checkout email.
- Django staff dashboard and built-in admin for movies, cinemas, shows, seats, and bookings.
- `seed_demo` command to add fictional demo movies, cinemas, upcoming shows, and seats.

## 1. Install and start the project

Run these commands in PowerShell from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. By default, the project uses a local SQLite database so it works without configuring a database server. Django's built-in staff dashboard is at `/manage/`; full content management is at `/admin/`.

## 2. Configure MySQL Community Server

1. Install and start MySQL Community Server. In MySQL Workbench, connect to the local server and run:

   ```sql
   CREATE DATABASE movie_ticket_booking
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

2. Set environment variables in the same PowerShell window you will use for Django. Enter your database password at the prompt so it is not saved in project files or shell history:

   ```powershell
   $env:DB_ENGINE = "mysql"
   $env:DB_NAME = "movie_ticket_booking"
   $env:DB_USER = "root"
   $securePassword = Read-Host "MySQL password" -AsSecureString
   $env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", $securePassword).Password
   $env:DB_HOST = "127.0.0.1"
   $env:DB_PORT = "3306"
   ```

3. With that same window and activated virtual environment, run:

   ```powershell
   python manage.py migrate
   python manage.py seed_demo
   python manage.py createsuperuser
   python manage.py runserver
   ```

`PyMySQL` is installed as a MySQLdb-compatible driver. Django creates the required `movies`, `theatres`, `shows`, `bookings`, and `seats` tables when migrations run. The `.env.example` file documents the supported configuration variables; Django does not read it automatically.

## 3. Project structure

```text
config/                         Django project settings and URL routing
bookings/                       Movie, cinema, show, seat, and booking app
  management/commands/seed_demo.py
templates/base.html             Shared navigation and layout
templates/bookings/             Movie, booking, and staff pages
static/css/site.css             Responsive cinema theme
static/js/                      Search navigation and seat-price display
requirements.txt
manage.py
```

## 4. Try the booking flow

1. Browse/search movies on the home page.
2. Open a movie, select a cinema, then choose an upcoming show.
3. Select one or more available seats, enter contact details, and confirm.
4. Save the unique booking reference. On **My Bookings**, enter that reference and the same email to retrieve it.

For staff management, sign in with the superuser created above. Movie and cinema management, show scheduling, and seat availability are in Django admin. The staff dashboard summarizes recent bookings.

## 5. Notes

- The browser's displayed ticket total is only a convenience. The server calculates the persisted amount from the selected show price and rechecks seat availability inside a database transaction.
- For MySQL, selected seat records are locked during confirmation. A second request for an already-booked seat is rejected.
- Keep database credentials and `DJANGO_SECRET_KEY` in environment variables. Set `DJANGO_DEBUG=False` and a private secret key before deployment.
- Demo movie titles and descriptions are fictional. Demo shows are scheduled for the next three days and can be created again safely with `seed_demo`.
