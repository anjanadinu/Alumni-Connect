# ALUMNI CONNECT
> **"Where Every Journey Stays Connected"**  
> Combined DBMS & Full Stack Web Development Project for Westbridge College

---

## 1. Project Overview & Architecture
**Alumni Connect** is an institutional community web application tailored for **Westbridge College**, a fictional multidisciplinary university. The platform unites current students and alumni through:
- **Alumni Directory** with asynchronous search & filters.
- **1-on-1 Mentorship Requests** between students and alumni.
- **Career Hub** for alumni-posted jobs and internships with admin approval.
- **Campus & Virtual Events** with capacity management and duplicate-preventing registration.
- **Alumni Success Stories** for public inspiration with admin moderation.
- **Administrative Portal** for department management, user approval verification, and mentorship oversight.

### Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript (Fetch API for dynamic directory search).
- **Backend**: Python 3.14, Django 6.1 (MVT architecture, Forms/ModelForms, ORM).
- **Database**: SQLite (`db.sqlite3`), inspected via **DB Browser for SQLite**.
- **Visual Design**: Professional collegiate theme in Navy Blue (`#142D4B`), Gold (`#D5AD61`), White (`#FFFFFF`), and Light Grey (`#F1F4F8`).

---

## 2. Database Design & Relational Schema
The database satisfies all DBMS academic criteria with 8 dedicated application tables (in addition to Django's built-in authentication tables):

| Table Name | Django Model | Primary Key | Foreign Keys / Key Constraints | Purpose |
|---|---|---|---|---|
| `community_department` | `Department` | `id` | `name` (UNIQUE) | Academic departments of the college. |
| `community_userprofile` | `UserProfile` | `id` | `user_id` (1:1 with `auth_user`), `department_id` (FK), `student_id` (UNIQUE when present), CHECK constraint on `graduation_year` | Extends users with roles, approval statuses, and role-specific data. |
| `community_event` | `Event` | `id` | `created_by_id` (FK to `UserProfile`), CHECK (`capacity > 0`) | Events created and managed by administrators. |
| `community_eventregistration` | `EventRegistration` | `id` | `user_profile_id` (FK), `event_id` (FK), `UNIQUE(user_profile_id, event_id)` | Junction table implementing the **Many-to-Many (M:N)** relationship. |
| `community_mentorshiprequest` | `MentorshipRequest` | `id` | `student_id` (FK to `UserProfile`), `alumni_id` (FK to `UserProfile`) | Two foreign keys to the same table with custom related names. |
| `community_careeropportunity` | `CareerOpportunity` | `id` | `posted_by_id` (FK to `UserProfile`), default status `'pending'` | Alumni job/internship posts moderated by administrators. |
| `community_successstory` | `SuccessStory` | `id` | `submitted_by_id` (FK to `UserProfile`), `is_active` boolean | Alumni milestone articles published directly with moderation. |
| `community_notification` | `Notification` | `id` | `recipient_id` (FK to `UserProfile`), `is_read` default `False` | Simple persistent notification bell for dashboards. |

### Normalization Explanation
- **1NF (First Normal Form)**: All attributes contain atomic, scalar values (single department foreign key, scalar graduation years and strings).
- **2NF (Second Normal Form)**: In junction tables like `EventRegistration`, the timestamp `registered_at` depends entirely on the compound key `(user_profile, event)`. Redundant data like event title or student name is not duplicated in the registration table.
- **3NF (Third Normal Form)**: Department titles are maintained in a dedicated `Department` table and referenced by `department_id` to eliminate transitive functional dependencies and update anomalies.

---

## 3. Demo Accounts & Credentials (Indian College Context)
All demo accounts come pre-seeded with realistic Indian campus data:

| Role | Username | Password | Email | Details |
|---|---|---|---|---|
| **Administrator** | `admin` | `admin123` | `admin@westbridge.edu.in` | **Dr. Rajesh Nambiar** (Dean of Alumni Relations & Student Affairs) |
| **Alumni (Microsoft)** | `ananya_iyer` | `alumni123` | `ananya.iyer@example.com` | **Ananya Iyer** - Senior Cloud Architect at Microsoft India, Bengaluru (Class of 2020) |
| **Alumni (Paytm)** | `rohit_verma` | `alumni123` | `rohit.verma@example.com` | **Rohit Verma** - AVP Product & Strategy at Paytm / One97, Mumbai (Class of 2018) |
| **Alumni (Tata Elxsi)** | `priya_nair` | `alumni123` | `priya.nair@example.com` | **Priya Nair** - Embedded Systems Engineer at Tata Elxsi, Trivandrum (Class of 2021) |
| **Alumni (Biocon)** | `vikram_kulkarni` | `alumni123` | `vikram.kulkarni@example.com` | **Vikram Kulkarni** - Research Scientist at Biocon Biologics, Bengaluru (Class of 2019) |
| **Student (Approved)** | `aarav_sharma` | `student123` | `aarav.sharma@westbridge.edu.in` | **Aarav Sharma** - 3rd Year B.Tech CSE (Roll: WB2023CS042) |
| **Student (Approved)** | `diya_patel` | `student123` | `diya.patel@westbridge.edu.in` | **Diya Patel** - 2nd Year MBA Finance (Roll: WB2024MBA18) |
| **Student (Pending)** | `arjun_reddy` | `student123` | `arjun.reddy@westbridge.edu.in` | **Arjun Reddy** - 1st Year Mechanical (Roll: WB2025ME105, in Admin Review Queue) |

---

## 4. Setup and Execution Instructions

### Step 1: Clone Repository & Open Directory
```powershell
cd "c:\Users\MY PC\Desktop\webdevelopment"
```

### Step 2: Apply Migrations & Seed Database
```powershell
python manage.py migrate
python seed_db.py
```

### Step 3: Run the Development Server
```powershell
python manage.py runserver
```
Open your browser and navigate to: **`http://127.0.0.1:8000/`**

### Step 4: Run Automated Tests
```powershell
python manage.py test community
```
*(All 6 unit & integration tests pass with 100% success).*

---

## 5. DBMS SQL Evidence Instructions (DB Browser for SQLite)
1. Launch **DB Browser for SQLite**.
2. Click **Open Database** and browse to `db.sqlite3` in this folder.
3. Open the file **`DBMS_SQL_QUERIES.sql`** included in this repository.
4. Execute each of the **14 SQL queries**:
   - Query 1: `SELECT` (All departments)
   - Query 2: `WHERE` (Filter alumni by department)
   - Query 3: `ORDER BY` (Alumni sorted by graduation year)
   - Query 4: `DISTINCT` (Unique graduation years)
   - Query 5: `Aggregate` (`COUNT(*)` approved alumni)
   - Query 6: `GROUP BY` (Count members per department)
   - Query 7: `HAVING` (Departments with >= 2 members)
   - Query 8: `INNER JOIN` (Event registrations with titles and attendee names)
   - Query 9: `Three-table JOIN` (Mentorship requests with student & mentor details)
   - Query 10: `LEFT JOIN` (Departments including zero-member departments)
   - Query 11: `Subquery` (Alumni graduating after the average cohort year)
   - Query 12: `INSERT` (Add sample practice department)
   - Query 13: `UPDATE` (Modify practice record)
   - Query 14: `DELETE` (Remove practice record cleanly)
5. Capture screenshots of each query execution showing the output pane.

---

## 6. Viva Examination Preparation Q&A

### Q1: What is the purpose of Alumni Connect?
**Answer**: It is a private, institution-specific platform for Westbridge College that bridges current students and alumni through mentorship, career opportunities, events, and success stories with administrative governance.

### Q2: How is the Many-to-Many relationship implemented?
**Answer**: Through the `EventRegistration` junction table connecting `UserProfile` and `Event`. It includes a compound `unique_together = ('user_profile', 'event')` constraint to prevent duplicate registrations and records the timestamp of each registration.

### Q3: How do you enforce security and role-based permissions?
**Answer**: All permissions are enforced **on the server side** in Django views using decorators (`@require_approved_member`, `@require_admin`) and server-side checks on user ownership and role. Browsers cannot bypass permissions by manipulating URLs or forms. Passwords are securely hashed with PBKDF2/SHA256.

### Q4: How does the Fetch API / AJAX feature work?
**Answer**: On the Alumni Directory page, as users filter by name, department, year, or profession, JavaScript asynchronously sends a `GET` request to `/api/directory/search/`. Django processes the request, filters using ORM `Q` queries, and returns JSON. JavaScript dynamically repopulates the card grid without a full page reload.
