# 📚 MyLibrary – Library Management System

A Django-based Library Management System designed to simplify book management, user registration, borrowing, returning, and administrative monitoring through a web-based interface.

The application provides a structured platform for managing a self-development-focused book collection, tracking book availability, maintaining borrowing history, and monitoring library activities through an administrative dashboard.

---

## 🚀 Project Overview

MyLibrary is a full-stack web application developed using Python and Django.

The project was initially developed as a console-based library management system and later transformed into a database-driven web application.

It focuses on simplifying library operations through authentication, book management, borrowing workflows, automated due-date tracking, fine calculation, and dashboard analytics.

## ✨ Key Features

### 👤 User Management
- User registration with name, email, and password.
- Email-based login authentication.
- Secure password handling through Django authentication.
- User-specific borrowing records and history.
- Logout functionality.

### 📖 Book Management
- Add, view, edit, and delete books.
- Manage book titles, authors, categories, and stock quantities.
- Upload book cover images.
- Search books by title or author.
- Filter books by category.
- Paginated book listings.

### 🔄 Borrowing and Returning
- Authenticated users can borrow available books.
- Automatic stock reduction when a book is borrowed.
- Automatic stock restoration when a book is returned.
- Automatic 14-day borrowing due date.
- Borrowing and return timestamps.
- Prevention of deleting books with active borrowing records.

### ⏰ Due Dates and Fine Calculation
- Automatic overdue tracking.
- Dynamic fine calculation.
- Fine rate of ₹5 per overdue day.
- Separate tracking of active and returned borrowing records.

### 📊 Administrative Dashboard
- Total book titles.
- Available stock quantity.
- Registered users.
- Currently borrowed books.
- Returned borrowing records.
- Low-stock book monitoring.
- Recent borrowing activities.
- Category-wise book statistics.
- Registered user information.

### 🔐 Access Control
- Staff-only administrative dashboard.
- Restricted book management operations.
- Login protection for borrowing and returning.
- Users can access only their own borrowing records.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python 3.13.5, Django 6.1.4 |
| Frontend | HTML5, CSS3, JavaScript |
| Database | SQLite |
| ORM | Django ORM |
| Image Processing | Pillow |
| Environment Configuration | python-dotenv |
| Database Connectivity Package | mysqlclient |
| Version Control | Git, GitHub |
| Development Environment | Visual Studio Code |

---

## 🏗️ Application Architecture

The application follows Django's Model-View-Template (MVT) architecture.

```text
             User / Browser
                    |
                    v
              Django URLs
                    |
                    v
               Views.py
          (Business Logic)
                    |
          +---------+---------+
          |                   |
          v                   v
       Models.py          Templates
          |              (HTML Pages)
          v                   |
       Django ORM             |
          |                   |
          v                   v
        SQLite <---------- Response
        Database
```

### Architecture Components

- **Models:** Define book and borrowing data structures.
- **Views:** Handle authentication, validation, business logic, and database operations.
- **Templates:** Render dynamic HTML pages.
- **URLs:** Map application routes to their corresponding views.
- **Static Files:** Store CSS and JavaScript resources.
- **Media Files:** Store uploaded book cover images.

---

## 🗄️ Database Design

The application uses SQLite with Django ORM.

### 1. Book Model

Stores book information.

| Field | Description |
|---|---|
| title | Book title |
| author | Author name |
| stock | Available stock quantity |
| category | Book category |
| cover_image | Uploaded book cover |

### 2. BorrowRecord Model

Maintains borrowing and returning information.

| Field | Description |
|---|---|
| user | Reference to the Django user |
| book | Reference to the borrowed book |
| borrowed_at | Borrowing date and time |
| due_date | Expected return date |
| returned_at | Actual return date and time |

### Relationships

- One user can have multiple borrowing records.
- One book can appear in multiple borrowing records.
- BorrowRecord connects users and books through foreign-key relationships.

---

## ⚙️ Important Backend Implementations

### Database Transactions

Used Django's `transaction.atomic()` and `select_for_update()` in borrowing and returning workflows to help maintain consistent stock updates.

### Authentication

Integrated Django authentication functions such as:

- `authenticate()`
- `login()`
- `logout()`
- `login_required`

### Access Control

Created a custom `staff_only` decorator to restrict administrative functionality to staff users.

### Search and Pagination

Implemented case-insensitive search using `icontains`, category filtering, and Django's `Paginator`.

### Dashboard Analytics

Used Django ORM functions:

- `Sum()`
- `Count()`
- `aggregate()`
- `annotate()`

### Fine Calculation

Overdue fine is calculated dynamically:

**Fine = Overdue Days × ₹5**

---

## 🧠 Technical Challenges and Solutions

| Challenge | Implementation / Solution |
|---|---|
| Converting a console-based project into a web application | Adopted Django MVT architecture |
| Managing structured book information | Designed Django models and SQLite database |
| Email-based authentication | Used email as the username and Django authentication |
| Maintaining book stock | Updated stock during borrowing and returning |
| Handling borrowing records | Created a separate BorrowRecord model |
| Tracking overdue books | Implemented due dates and dynamic fine calculation |
| Restricting administrative access | Developed a custom staff-only decorator |
| Managing book cover images | Integrated Pillow and Django media handling |
| Displaying large book collections | Implemented search, category filtering, and pagination |
| Generating dashboard statistics | Used Django ORM aggregation and annotations |

---

## 📂 Project Structure

```text
Library_Management_web/
│
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── library/
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_book_category.py
│   │   ├── 0003_alter_book_category.py
│   │   ├── 0004_book_cover_image.py
│   │   └── 0005_borrowrecord_due_date.py
│   │
│   ├── static/
│   │   └── library/
│   │       ├── css/
│   │       │   └── style.css
│   │       └── js/
│   │           └── script.js
│   │
│   ├── templates/
│   │   └── library/
│   │       ├── add_book.html
│   │       ├── books.html
│   │       ├── dashboard.html
│   │       ├── edit_book.html
│   │       ├── home.html
│   │       ├── login.html
│   │       ├── my_borrowed_books.html
│   │       ├── my_borrowing_history.html
│   │       └── register.html
│   │
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── media/
│   └── book_covers/
│
├── staticfiles/
│   └── (Collected static files)
│
├── .env
├── .gitignore
├── fetch_book_covers.py
├── library_db
├── manage.py
├── requirements.txt
└── README.md
```

---

## 💻 Installation and Setup

### Prerequisites

- Python 3.13 or compatible version.
- Git.
- Visual Studio Code or another code editor.

### Step 1: Clone the Repository

```bash
git clone https://github.com/PavanKumar-393/Library-Management-system-Project.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Library_Management_web
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Create an Administrator Account

```bash
python manage.py createsuperuser
```

### Step 8: Start the Development Server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

Django administration:

http://127.0.0.1:8000/admin/

---

## 🔒 Security Considerations

- Passwords are managed through Django's built-in password hashing.
- Administrative pages are protected through staff authorization.
- Authenticated users can access only their own borrowing records.
- Borrowing and returning operations require POST requests.
- Environment variables should be used for sensitive configuration.
- Secret keys, environment files, and private database files should not be committed to a public repository.

---

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Python backend development.
- Django MVT architecture.
- Relational database design.
- Django ORM and database migrations.
- User authentication and authorization.
- CRUD operations.
- Database transactions.
- File uploads and media handling.
- Search, filtering, and pagination.
- Business logic implementation.
- Dashboard development and data aggregation.
- Git and GitHub version control.

---

## 🔮 Future Enhancements

- Online deployment with a public application URL.
- Email notifications for due dates and overdue books.
- Improved reporting and visualization.
- Book reservation functionality.
- Enhanced automated testing.
- Additional security and production optimizations.

---

## 👨‍💻 Developer

**Pavan Kumar Y**

GitHub: https://github.com/PavanKumar-393

---

⭐ If you find this project interesting, feel free to explore the repository and share your feedback.

