# Awesome Assam - Demo Tourism Portal & Statutory Management System

> **Centralized Digital Governance Platform implemented under the Assam Tourism (Development and Registration) Act, 2024.**  
> Built strictly following the statutory service registration specifications in `Assam_Tourism_Service_Registration_Forms.pdf`.

---

## 🏛️ Statutory System Architecture & Workflow

The system enforces the end-to-end statutory lifecycle mandated by the Government of Assam:

```
                              ┌─────────────────────┐
                              │      HOME PAGE      │
                              └──────────┬──────────┘
                                         │
                              ┌──────────▼──────────┐
                              │  LOGIN / REGISTER   │
                              └──────────┬──────────┘
                                         │
             ┌───────────────────────────┼───────────────────────────┐
             │                           │                           │
             ▼                           ▼                           ▼
       ┌───────────┐              ┌───────────┐              ┌───────────────┐
       │  TOURIST  │              │   GUIDE   │              │PROPERTY OWNER │
       └─────┬─────┘              └─────┬─────┘              └───────┬───────┘
             │                          │                              │
     (No District Assigned)             │                              │
             │                    NORMAL ACCOUNT                 NORMAL ACCOUNT
             │                          │                              │
             │                          ▼                              ▼
             │                 ┌───────────────────┐        ┌────────────────────┐
             │                 │ ADD GUIDE SERVICE │        │ ADD / REGISTER     │
             │                 │ / PACKAGE         │        │ PROPERTY (Homestay)│
             │                 └─────────┬─────────┘        └─────────┬──────────┘
             │                           │                             │
             │                           └──────────────┬──────────────┘
             │                                          │
             │                                          ▼
             │                              ┌─────────────────────────┐
             │                              │  DISTRICT IDENTIFIED    │
             │                              └───────────┬─────────────┘
             │                                          │
             │                                          ▼
             │                              ┌─────────────────────────┐
             │                              │       DTO REVIEW        │
             │                              └───────────┬─────────────┘
             │                                          │
             │                             ┌────────────┴────────────┐
             │                             ▼                         ▼
             │                       ┌───────────┐             ┌───────────┐
             │                       │ APPROVED  │             │ REJECTED  │
             │                       └─────┬─────┘             └─────┬─────┘
             │                             │                         │
             │                             ▼                         ▼
             │                       ┌───────────┐             ┌───────────┐
             │                       │ PUBLISHED │             │ RESUBMIT  │
             │                       └─────┬─────┘             └───────────┘
             ▼                             │
       ┌───────────┐                       │
       │  SEARCH   │◄──────────────────────┘
       └─────┬─────┘
             │
     ┌───────┴───────┐
     ▼               ▼
┌─────────┐    ┌──────────┐
│  GUIDE  │    │ PROPERTY │
└────┬────┘    └────┬─────┘
     │              │
     └───────┬──────┘
             │
             ▼
       ┌───────────┐
       │   BOOK    │
       └─────┬─────┘
             │
             ▼
       ┌───────────┐
       │  SERVICE  │
       └─────┬─────┘
             │
     ┌───────┴───────┐
     ▼               ▼
┌─────────┐    ┌───────────┐
│ REVIEW  │    │ GRIEVANCE │
└─────────┘    └─────┬─────┘
                     │
                     ▼
             ┌───────────────────┐
             │ IDENTIFY PROVIDER │
             └───────┬───────────┘
                     │
                     ▼
             ┌───────────────────┐
             │ IDENTIFY DISTRICT │
             └───────┬───────────┘
                     │
                     ▼
             ┌───────────────────┐
             │     FIND DTO      │
             └───────┬───────────┘
                     │
                     ▼
             ┌───────────────────┐
             │ DTO INVESTIGATION │
             └───────┬───────────┘
                     │
       ┌─────────────┼─────────────┐
       ▼             ▼             ▼
  ┌──────────┐ ┌───────────┐ ┌──────────────┐
  │ RESOLVED │ │ ESCALATE  │ │ OTHER ACTION │
  └────┬─────┘ └─────┬─────┘ └──────┬───────┘
       │             │              │
       └─────────────┼──────────────┘
                     │
                     ▼
             ┌──────────────────┐
             │ TOURIST NOTIFIED │
             └──────────────────┘
```

---

## 📁 Project Directory Structure

```
assam-tourism/
│
├── app/
│   ├── main.py                  # FastAPI assembly, mounts, templates & page routes
│   │
│   ├── core/
│   │   ├── config.py            # Environment settings & statutory constants
│   │   ├── security.py          # Native bcrypt password hashing & JWT handling
│   │   └── dependencies.py      # OAuth2 / Cookie / Query session extraction & RBAC
│   │
│   ├── database/
│   │   ├── base.py              # SQLAlchemy declarative base
│   │   ├── session.py           # SQLite engine & scoped session factory
│   │   └── database.py          # 35 Assam districts seeder & statutory demo fixtures
│   │
│   ├── models/
│   │   ├── user.py              # Tourist, Guide, Property Owner, DTO, Admin accounts
│   │   ├── district.py          # All 35 official administrative districts of Assam
│   │   ├── officer.py           # District Tourism Officers (DTO)
│   │   ├── guide.py             # Form 2.A - 2.C Guide profiles & registration credentials
│   │   ├── guide_package.py     # Form 2.D - 2.G Guide tour packages & safety rules
│   │   ├── property.py          # Form 1.A - 1.G Homestay/Accommodation registration
│   │   ├── booking.py           # Universal booking records & statutory links
│   │   ├── grievance.py         # Section 8 & 9 statutory consumer redressal
│   │   ├── review.py            # Verified guest reviews & ratings
│   │   └── notification.py      # Real-time statutory notification feed
│   │
│   ├── schemas/
│   │   ├── auth.py              # Login & JWT token schemas
│   │   ├── user.py              # Registration schemas (role-dependent district rule)
│   │   ├── district.py          # District DTO registry schema
│   │   ├── officer.py           # Officer profiles
│   │   ├── guide.py             # Guide profile schemas
│   │   ├── guide_package.py     # Guide package creation & review schemas
│   │   ├── property.py          # Homestay creation & review schemas
│   │   ├── booking.py           # Booking creation & retrieval schemas
│   │   ├── grievance.py         # Statutory grievance & DTO investigation action
│   │   ├── review.py            # Guest reviews
│   │   └── notification.py      # User notifications
│   │
│   ├── routers/
│   │   ├── auth.py              # Login, register, me, logout endpoints
│   │   ├── tourist.py           # Tourist dashboard, bookings & grievances
│   │   ├── guide.py             # Guide profile, package submission & dashboard
│   │   ├── property_owner.py    # Homestay registration, resubmission & dashboard
│   │   ├── booking.py           # Universal booking engine
│   │   ├── review.py            # Verified guest review engine
│   │   ├── grievance.py         # Tourist grievance lodging & tracking
│   │   ├── dto.py               # DTO review queue & statutory decision hearings
│   │   ├── admin.py             # State-wide analytics & 35-district administration
│   │   └── public.py            # Public search & discovery API
│   │
│   ├── services/
│   │   ├── auth_service.py          # Credential verification & registration rules
│   │   ├── routing_service.py       # District identification & DTO officer locator
│   │   ├── registration_service.py  # Form 1 & Form 2 statutory registration
│   │   ├── guide_service.py         # Package creation & DTO approval
│   │   ├── property_service.py      # Property registration, DTO review & resubmit
│   │   ├── booking_service.py       # Booking reservation & provider linkage
│   │   ├── grievance_service.py     # Full Section 8 redressal workflow
│   │   └── notification_service.py  # Automated event dispatching
│   │
│   ├── utils/
│   │   ├── file_upload.py       # Upload handlers for docs, ID proof & showcase photos
│   │   ├── validators.py        # Phone, PIN code & license number validators
│   │   └── helpers.py           # Unique statutory ID & license generators
│   │
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
│           ├── rhino.jpg        # Kaziranga Great One-Horned Rhinoceros (Photorealistic)
│           ├── bihu_dance.jpg         # Rongali Bihu Cultural Traditions
│           ├── river.jpg        # Mighty Brahmaputra River & Majuli Island Sunset
│           ├── tea.jpg          # Rolling Emerald Assam Tea Estates
│           ├── Seal_of_Assam.svg# Official State Emblem
│           ├── map.png          # Assam Territorial Map
│           └── gamusa_diamond_flower.png # Traditional Gamusa Motif
│
├── templates/
│   ├── base.html                # Govt header, A-/A/A+ font zoom, EN/Assamese toggle
│   ├── public/
│   │   ├── index.html           # 4-Photo Hero Slider, 35 Districts Grid, Search
│   │   ├── destinations.html    # Signature Assam Tourism Circuits
│   │   ├── guides.html          # Public Certified Guide Explorer & Tour Booking
│   │   └── properties.html      # Public Homestay Explorer & Room Booking
│   │
│   ├── auth/
│   │   ├── login.html           # Multi-role login with quick demo credentials
│   │   └── register.html        # Dynamic Role Selector (Tourist hides district; Guide/Owner requires it)
│   │
│   ├── tourist/
│   │   ├── dashboard.html       # Bookings, Review Modal, Grievance Lodging Modal
│   │   ├── bookings.html        # Full booking history
│   │   ├── grievances.html      # Statutory Section 8 grievance progression tracker
│   │   └── reviews.html         # Trip reviews
│   │
│   ├── guide/
│   │   ├── dashboard.html       # Guide status, packages queue & bookings
│   │   ├── profile.html         # Section 2.A-2.C Guide Credentials
│   │   ├── add_service.html     # Form 2.D-2.G Guide Package Registration
│   │   ├── packages.html        # All guide packages
│   │   └── bookings.html        # Tour bookings
│   │
│   ├── property_owner/
│   │   ├── dashboard.html       # Homestay queue, approvals & bookings
│   │   ├── register_property.html # Form 1.A-1.G Homestay Registration
│   │   ├── properties.html      # Registered property registry & resubmit
│   │   ├── profile.html         # Operator credentials
│   │   └── bookings.html        # Guest bookings
│   │
│   ├── dto/
│   │   ├── dashboard.html       # Unified DTO Review Queue (Homestays, Packages, Grievances)
│   │   ├── property_requests.html # Homestay inspection queue
│   │   ├── guide_requests.html  # Guide package verification
│   │   ├── grievances.html      # Section 8 statutory investigation hearing
│   │   └── reports.html         # Statutory registry & inspection reports
│   │
│   └── admin/
│       └── dashboard.html       # State-wide oversight across 35 districts
│
├── tests/                       # Complete Pytest test suite (100% Pass)
│   ├── conftest.py
│   ├── test_auth.py             # Role-dependent district visibility tests
│   ├── test_dto_routing.py      # DTO review, approval, rejection & resubmission
│   ├── test_bookings.py         # Booking verification
│   └── test_grievances.py       # Full end-to-end statutory grievance chain
│
├── uploads/                     # Categorized document and image uploads
├── requirements.txt
└── README.md
```

---

## 🔑 Pre-Seeded Statutory Demo Accounts

All accounts use password: `Assam@2024`

| Role | Account Email | Name | District Jurisdiction | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Tourist** | `tourist@example.com` | Arjun Sharma | Outstation (None) | District field strictly hidden/not applicable |
| **Guide** | `guide@example.com` | Manabendra Saikia | Golaghat (Kaziranga) | Certified Naturalist Guide |
| **Property Owner** | `owner@example.com` | Bipul Saikia | Golaghat | Kaziranga Orchid Eco-Cottage |
| **DTO Golaghat** | `dto.golaghat@assam.gov.in` | DTO Golaghat | Golaghat District | Presiding Officer for Kaziranga |
| **DTO Majuli** | `dto.majuli@assam.gov.in` | DTO Majuli | Majuli District | Presiding Officer for River Island |
| **DTO Kamrup** | `dto.kamrup@assam.gov.in` | DTO Kamrup Metro | Kamrup Metropolitan | Presiding Officer for Guwahati |
| **Admin** | `admin@assamtourism.gov.in` | State Tourism Directorate | All 35 Districts | State-wide Oversight |

---

## ⚡ Quick Start

### 1. Run the Application Server
```powershell
cd assam-tourism
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```
Access the portal at: **`http://localhost:8080`**

### 2. Execute Pytest Test Suite
```powershell
cd c:\Tourism\assam-tourism
python -m pytest tests/ -v
```
*All 9 test cases covering authentication, role isolation, DTO approval, and the grievance redressal chain will execute and pass.*

---

## ♿ Accessibility & Cultural Features
1. **Dynamic Font Scaling (A- / A / A+):** Zoom font size dynamically from `12px` to `22px` with persistent `localStorage` preference.
2. **Bilingual Support (English & অসমীয়া):** Instant client-side localization toggle between English and Assamese.
3. **Four Showcase Cultural Assets:**
   - Great Indian One-Horned Rhinoceros grazing in Kaziranga elephant grass (`/static/images/rhino.jpg`).
   - Authentic Rongali Bihu folk dance & dhol rhythms (`/static/images/bihu_dance.jpg`).
   - Mighty Brahmaputra river golden sunset and Majuli ferry (`/static/images/river.jpg`).
   - Emerald green rolling Assam tea garden hills (`/static/images/tea.jpg`).
4. **All 35 Districts Coverage:** Full administrative directory from Baksa to West Karbi Anglong, linked to designated District Tourism Offices.
