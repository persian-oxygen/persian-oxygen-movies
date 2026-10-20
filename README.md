# Persian Oxygen Movies

**A Django-powered platform for discovering movies and TV series.**

Persian Oxygen Movies is a web application developed under the Persian Oxygen brand. It provides a cinematic browsing experience for exploring movies and television series, discovering content by category, and managing a personalized viewing experience.

**پلتفرم فیلم و سریال پرشین اکسیژن**

پرشین اکسیژن موویز یک وب‌سایت مبتنی بر جنگو است که با هدف مرور، کشف و دسترسی به اطلاعات فیلم‌ها و سریال‌ها توسعه داده شده است. این پروژه امکاناتی برای دسته‌بندی محتوا، مدیریت حساب کاربری، ثبت دیدگاه و امتیازدهی و شخصی‌سازی تجربه تماشا فراهم می‌کند.

---

## Table of Contents

- [English](#english)
- [فارسی](#فارسی)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Running the Project](#running-the-project)
- [Development Workflow](#development-workflow)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)

---

# English

## About the Project

Persian Oxygen Movies is a Django-based movie and TV series website designed to organize entertainment content in a user-friendly interface.

The project combines content discovery, account management, and interactive features in one platform. Its architecture is intended to support ongoing development and the addition of new features.

## Features

### Content Discovery
- Browse movies and TV series.
- Explore content through categories and genres.
- Search for available titles.
- View dedicated content pages with relevant information.
- Access available download links where configured.

### User Accounts
- User registration and authentication.
- Account activation through email, when configured.
- Personal profile and account dashboard.
- Password change and password reset functionality.
- Account security and settings pages.

### Personalized Experience
- Personal watchlist.
- Favorite titles.
- Watch history and continue-watching functionality.
- User ratings and reviews.
- Personal account dashboard.

### Community and Interaction
- Commenting on content.
- Comment editing and moderation features.
- Reporting inappropriate comments or content.
- User reactions and rating interactions.

### Interface and Administration
- Responsive page layouts.
- Reusable Django templates.
- Custom styling and JavaScript interactions.
- Django administrative interface for content management.

*Feature availability depends on the relevant application configuration and implementation.*

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Django | Web application framework |
| HTML5 | Page structure |
| CSS3 | Styling and responsive layouts |
| JavaScript | Interactive functionality |
| Django Template Language | Dynamic server-rendered pages |
| Git | Version control |
| GitHub | Source code hosting and collaboration |

## Project Structure

The repository is organized around Django applications, templates, static assets, and project configuration.

```text
Website/
├── account/                 # User accounts and profile functionality
├── blog/                    # Movie, TV series, and content functionality
├── comment/                 # Comment and interaction features
├── templates/
│   ├── blog/                # Content and listing templates
│   ├── registration/        # Authentication and account templates
│   └── star_ratings/        # Rating widget templates
├── static/
│   ├── admin/               # Administrative static assets
│   └── admin_old/           # Legacy administrative assets
├── media/                   # User-uploaded and content media
├── manage.py                # Django management utility
└── README.md                # Project documentation
```

*This is a high-level overview; the actual repository may contain additional applications, configuration packages, and assets.*

## Getting Started

### Prerequisites

Before running the project, make sure you have:

- Python 3.13 or a compatible version.
- Git.
- A supported database configured for the project.
- Access to any required environment variables and dependencies.

### 1. Clone the Repository

```bash
git clone https://github.com/persian-oxygen/persian-oxygen-movies.git
cd persian-oxygen-movies
```

### 2. Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

If the repository contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

If dependency files are not present, install the project's verified dependencies before proceeding.

### 4. Configure Environment Variables

Create a local environment configuration using the settings expected by the project.

Typical settings may include:

```env
SECRET_KEY=replace-with-a-secure-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

These are illustrative values. Use the actual variable names and configuration supported by the project's settings. Never commit production secrets to GitHub.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Create an Administrator Account

```bash
python manage.py createsuperuser
```

### 7. Start the Development Server

```bash
python manage.py runserver
```

Open the local address displayed by Django in your browser.

## Configuration

Before running the application, verify the following:

- Database connection and credentials.
- Django `SECRET_KEY` and `DEBUG` settings.
- Allowed hosts.
- Static file configuration.
- Media storage and upload paths.
- Email settings if account activation or password reset emails are enabled.
- Any external services required by the project.

## Development Workflow

The project uses Git for version control.

```bash
git status
git add .
git commit -m "Describe the changes"
git push origin main
```

Use descriptive commit messages and review staged files before committing.

## Security

- Keep secret keys, passwords, tokens, and private credentials out of version control.
- Disable debug mode in production.
- Configure allowed hosts appropriately.
- Validate uploaded files and user input.
- Protect administrative endpoints and authenticated user actions.
- Review media storage permissions and database access before deployment.

## Contributing

Contributions and constructive feedback are welcome.

1. Create a branch for your changes.
2. Make focused, well-documented updates.
3. Test the affected functionality.
4. Submit your changes for review.

## License

No license has been specified in this repository documentation yet. Unless a license is added, the project's reuse and redistribution permissions should not be assumed.

---

# فارسی

## درباره پروژه

**پرشین اکسیژن موویز** یک وب‌سایت فیلم و سریال مبتنی بر فریم‌ورک Django است که با هدف ایجاد تجربه‌ای منظم و کاربرپسند برای کشف و مرور محتوای سینمایی توسعه داده شده است.

این پروژه امکانات مرتبط با نمایش و دسته‌بندی محتوا، جست‌وجوی فیلم و سریال، مدیریت حساب کاربری و تعامل کاربران را در یک ساختار قابل توسعه گرد هم می‌آورد.

## امکانات پروژه

### کشف فیلم و سریال
- مرور فیلم‌ها و سریال‌ها.
- مشاهده محتوا بر اساس دسته‌بندی و ژانر.
- جست‌وجوی عناوین.
- نمایش صفحات اختصاصی محتوا و اطلاعات مرتبط.
- دسترسی به لینک‌های دانلود موجود، در صورت پیکربندی.

### حساب کاربری
- ثبت‌نام و ورود کاربران.
- فعال‌سازی حساب از طریق ایمیل، در صورت فعال بودن تنظیمات مربوطه.
- پروفایل شخصی و داشبورد کاربر.
- تغییر رمز عبور و بازیابی آن.
- مدیریت تنظیمات و امنیت حساب کاربری.

### تجربه تماشای شخصی‌سازی‌شده
- فهرست تماشا (Watchlist).
- فهرست فیلم‌های موردعلاقه.
- تاریخچه تماشا و ادامه تماشای محتوا.
- ثبت امتیاز و نظر.
- داشبورد اختصاصی برای مدیریت فعالیت‌های کاربر.

### تعامل کاربران
- ثبت دیدگاه برای محتوا.
- ویرایش و مدیریت دیدگاه‌ها.
- گزارش دیدگاه‌ها یا محتوای نامناسب.
- واکنش کاربران و تعامل با سیستم امتیازدهی.

### رابط کاربری و مدیریت
- طراحی صفحات واکنش‌گرا.
- استفاده از قالب‌های قابل استفاده مجدد Django.
- استایل‌دهی اختصاصی و تعاملات JavaScript.
- پنل مدیریت Django برای مدیریت محتوا.

*فعال بودن هر قابلیت به پیاده‌سازی و تنظیمات بخش مربوطه بستگی دارد.*

## فناوری‌های استفاده‌شده

| فناوری | کاربرد |
|---|---|
| Python | زبان اصلی برنامه‌نویسی |
| Django | فریم‌ورک توسعه وب |
| HTML5 | ساختار صفحات |
| CSS3 | طراحی ظاهری و واکنش‌گرایی |
| JavaScript | پیاده‌سازی تعاملات صفحات |
| Django Template Language | تولید صفحات پویا |
| Git | مدیریت نسخه‌های کد |
| GitHub | میزبانی مخزن و همکاری توسعه‌دهندگان |

## ساختار پروژه

پروژه از برنامه‌های Django، قالب‌های HTML، فایل‌های استاتیک و تنظیمات مربوط به اجرای وب‌سایت تشکیل شده است.

- `account/` — حساب‌های کاربری و پروفایل‌ها
- `blog/` — قابلیت‌های مرتبط با فیلم، سریال و محتوا
- `comment/` — دیدگاه‌ها و امکانات تعاملی
- `templates/` — قالب‌های صفحات وب
- `static/` — فایل‌های CSS، JavaScript و سایر منابع استاتیک
- `media/` — فایل‌های رسانه‌ای و محتوای بارگذاری‌شده
- `manage.py` — ابزار مدیریت پروژه Django
- `README.md` — مستندات پروژه

## راه‌اندازی پروژه

### پیش‌نیازها

برای اجرای پروژه به Python، Git، پایگاه داده پشتیبانی‌شده و وابستگی‌های موردنیاز پروژه نیاز دارید.

### ۱. دریافت مخزن

```bash
git clone https://github.com/persian-oxygen/persian-oxygen-movies.git
cd persian-oxygen-movies
```

### ۲. ایجاد محیط مجازی

در ویندوز:

```bash
python -m venv .venv
.venv\Scripts\activate
```

در لینوکس و macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### ۳. نصب وابستگی‌ها

اگر فایل `requirements.txt` در مخزن موجود است:

```bash
pip install -r requirements.txt
```

### ۴. تنظیم متغیرهای محیطی

متغیرهای محیطی موردنیاز پروژه را مطابق تنظیمات واقعی آن تعریف کنید؛ از جمله کلید محرمانه Django، حالت اجرا، میزبان‌های مجاز، اطلاعات پایگاه داده و تنظیمات ایمیل.

### ۵. اعمال تغییرات پایگاه داده

```bash
python manage.py migrate
```

### ۶. ساخت کاربر مدیر

```bash
python manage.py createsuperuser
```

### ۷. اجرای سرور توسعه

```bash
python manage.py runserver
```

پس از اجرا، آدرس محلی نمایش‌داده‌شده در ترمینال را در مرورگر باز کنید.

## نکات امنیتی

- اطلاعات محرمانه را در مخزن عمومی قرار ندهید.
- در محیط عملیاتی، حالت `DEBUG` را غیرفعال کنید.
- دسترسی به پنل مدیریت را به‌درستی کنترل کنید.
- اعتبارسنجی فایل‌های بارگذاری‌شده و ورودی کاربران را بررسی کنید.
- پیش از انتشار نهایی، تنظیمات پایگاه داده، ایمیل و فایل‌های رسانه‌ای را بازبینی کنید.

## مشارکت در توسعه

برای مشارکت در توسعه پروژه، تغییرات را در یک شاخه جداگانه انجام دهید، قابلیت‌های تغییرکرده را آزمایش کنید و برای هر تغییر یک پیام کامیت واضح بنویسید.

## مجوز استفاده

در حال حاضر مجوز مشخصی در این مستندات معرفی نشده است. تا زمانی که مجوز رسمی به مخزن اضافه نشود، نباید مجاز بودن بازنشر یا استفاده مجدد از کد را فرض کرد.

---

**Persian Oxygen Movies — Built with Django. Designed for a cinematic experience.**

**پرشین اکسیژن موویز — توسعه‌یافته با Django برای تجربه‌ای سینمایی.**