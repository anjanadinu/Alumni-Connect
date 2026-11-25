"""
Database Seeding Script for Westbridge College Alumni Connect (Indian Collegiate Context).
Creates realistic sample data including:
- 5 Academic Departments
- 1 Administrator account (admin / admin123)
- 4 Verified Indian Alumni accounts (Infosys, Tata Consultancy Services, Microsoft India, Biocon)
- 3 Indian Student accounts (2 approved, 1 pending)
- 4 College Events & sample registrations with Indian campus venues
- 3 Mentorship Requests (pending & accepted)
- 4 Career Opportunities in Bengaluru, Hyderabad, Pune, etc.
- 3 Alumni Success Stories
- Sample Notifications
"""
import os
import django
from datetime import date, time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alumni_connect.settings')
django.setup()

from django.contrib.auth.models import User
from community.models import (
    Department, UserProfile, Event, EventRegistration,
    MentorshipRequest, CareerOpportunity, SuccessStory, Notification
)

def seed_database():
    print("Beginning database seeding with Indian context...")

    # Clear previous mock data for a clean slate
    Notification.objects.all().delete()
    SuccessStory.objects.all().delete()
    CareerOpportunity.objects.all().delete()
    MentorshipRequest.objects.all().delete()
    EventRegistration.objects.all().delete()
    Event.objects.all().delete()
    UserProfile.objects.all().delete()
    User.objects.all().delete()
    Department.objects.all().delete()

    # 1. Departments
    departments_data = [
        ("Department of Computer Science & Engineering", "Computing, Software Engineering, AI & Cyber Security"),
        ("Department of Electronics & Communication Engineering", "VLSI, Embedded Systems, Signal Processing, and IoT"),
        ("Department of Management Studies", "MBA Finance, Marketing, Operations, and Business Analytics"),
        ("Department of Mechanical Engineering", "Robotics, Thermal Engineering, and Automotive Systems"),
        ("Department of Biotechnology & Life Sciences", "Biotechnology, Molecular Diagnostics, and Bioinformatics"),
    ]

    dept_objs = {}
    for name, desc in departments_data:
        dept, _ = Department.objects.get_or_create(name=name, defaults={'description': desc})
        dept_objs[name] = dept
    print(f"Created/Verified {len(dept_objs)} departments.")

    # 2. Administrator
    admin_user = User.objects.create_superuser(
        username='admin',
        email='admin@westbridge.edu.in',
        first_name='Dr. Rajesh',
        last_name='Nambiar'
    )
    admin_user.set_password('admin123')
    admin_user.save()
    
    admin_profile = UserProfile.objects.create(
        user=admin_user,
        role='admin',
        approval_status='approved',
        department=dept_objs["Department of Computer Science & Engineering"]
    )
    print("Created Admin user: admin (Dr. Rajesh Nambiar, password: admin123)")

    # 3. Alumni Accounts (Indian graduates across tech hubs)
    alumni_data = [
        {
            'username': 'ananya_iyer',
            'email': 'ananya.iyer@example.com',
            'first_name': 'Ananya',
            'last_name': 'Iyer',
            'dept': dept_objs["Department of Computer Science & Engineering"],
            'year': 2020,
            'job': 'Senior Cloud Architect',
            'company': 'Microsoft India (R&D Bengaluru)',
            'skills': 'Distributed Systems, Python, Azure, Kubernetes, System Design',
            'experience': '6 years designing scalable cloud infrastructure and mentor for student hackathons.',
            'interests': 'Cloud computing, Backend systems, Campus-to-corporate mentorship'
        },
        {
            'username': 'rohit_verma',
            'email': 'rohit.verma@example.com',
            'first_name': 'Rohit',
            'last_name': 'Verma',
            'dept': dept_objs["Department of Management Studies"],
            'year': 2018,
            'job': 'AVP - Product & Strategy',
            'company': 'Paytm / One97 Communications',
            'skills': 'Fintech, Product Management, UPI Payments, Digital Growth',
            'experience': '8 years scaling Indian digital payments and financial inclusion ecosystems in Mumbai.',
            'interests': 'Fintech innovations, Product management roadmaps, Startup pitching'
        },
        {
            'username': 'priya_nair',
            'email': 'priya.nair@example.com',
            'first_name': 'Priya',
            'last_name': 'Nair',
            'dept': dept_objs["Department of Electronics & Communication Engineering"],
            'year': 2021,
            'job': 'Embedded Firmware Engineer',
            'company': 'Tata Elxsi (Trivandrum/Bengaluru)',
            'skills': 'RTOS, Embedded C, Microcontrollers, CAN Bus, IoT',
            'experience': 'Specializes in automotive electronic control units and telematics systems.',
            'interests': 'Hardware systems, Women in Tech, Embedded systems projects'
        },
        {
            'username': 'vikram_kulkarni',
            'email': 'vikram.kulkarni@example.com',
            'first_name': 'Vikram',
            'last_name': 'Kulkarni',
            'dept': dept_objs["Department of Biotechnology & Life Sciences"],
            'year': 2019,
            'job': 'Lead Research Scientist',
            'company': 'Biocon Biologics (Bengaluru)',
            'skills': 'Fermentation Technology, R, Computational Biology, Biopharma GMP',
            'experience': '5+ years in recombinant biopharmaceutical development and clinical bioprocesses.',
            'interests': 'Biotech startups, Higher studies guidance (GATE/CSIR-NET)'
        }
    ]

    alumni_profiles = []
    for d in alumni_data:
        u = User.objects.create_user(
            username=d['username'],
            email=d['email'],
            password='alumni123',
            first_name=d['first_name'],
            last_name=d['last_name']
        )
        p = UserProfile.objects.create(
            user=u,
            role='alumni',
            approval_status='approved',
            department=d['dept'],
            graduation_year=d['year'],
            current_job=d['job'],
            company=d['company'],
            skills=d['skills'],
            experience=d['experience'],
            interests=d['interests']
        )
        alumni_profiles.append(p)
    print(f"Created {len(alumni_profiles)} Indian Alumni accounts (password: alumni123)")

    # 4. Student Accounts
    student_data = [
        {
            'username': 'aarav_sharma',
            'email': 'aarav.sharma@westbridge.edu.in',
            'first_name': 'Aarav',
            'last_name': 'Sharma',
            'dept': dept_objs["Department of Computer Science & Engineering"],
            'student_id': 'WB2023CS042',
            'course': 'B.Tech Computer Science',
            'year': '3rd Year',
            'status': 'approved'
        },
        {
            'username': 'diya_patel',
            'email': 'diya.patel@westbridge.edu.in',
            'first_name': 'Diya',
            'last_name': 'Patel',
            'dept': dept_objs["Department of Management Studies"],
            'student_id': 'WB2024MBA18',
            'course': 'MBA (Finance & Marketing)',
            'year': '2nd Year',
            'status': 'approved'
        },
        {
            'username': 'arjun_reddy',
            'email': 'arjun.reddy@westbridge.edu.in',
            'first_name': 'Arjun',
            'last_name': 'Reddy',
            'dept': dept_objs["Department of Mechanical Engineering"],
            'student_id': 'WB2025ME105',
            'course': 'B.Tech Mechanical Engineering',
            'year': '1st Year',
            'status': 'pending'  # Demonstrates admin approval queue
        }
    ]

    student_profiles = []
    for s in student_data:
        u = User.objects.create_user(
            username=s['username'],
            email=s['email'],
            password='student123',
            first_name=s['first_name'],
            last_name=s['last_name']
        )
        p = UserProfile.objects.create(
            user=u,
            role='student',
            approval_status=s['status'],
            department=s['dept'],
            student_id=s['student_id'],
            course=s['course'],
            current_year=s['year']
        )
        student_profiles.append(p)
    print(f"Created {len(student_profiles)} Indian Student accounts (password: student123)")

    # 5. College Events (Indian campus style)
    events_data = [
        {
            'title': 'Grand Alumni Homecoming & Silver Jubilee Gala 2026',
            'date': date(2026, 12, 19),
            'time': time(17, 30),
            'venue': 'APJ Abdul Kalam Memorial Auditorium, Main Campus',
            'capacity': 250,
            'desc': 'Our flagship annual college reunion gathering alumni across batches. Evening includes cultural performances, felicitation of distinguished alumni, campus dinner, and networking.'
        },
        {
            'title': 'National Conclave on Generative AI & Cloud Innovation',
            'date': date(2026, 12, 28),
            'time': time(10, 0),
            'venue': 'Sir M. Visvesvaraya Seminar Hall, Tech Block',
            'capacity': 120,
            'desc': 'Distinguished tech alumni leading industry keynotes on GenAI deployments, microservices architectures, and technical interview roadmaps for engineering students.'
        },
        {
            'title': 'Start-up Pitch Fest: Innovation to Enterprise',
            'date': date(2027, 1, 15),
            'time': time(11, 0),
            'venue': 'Incubation & Entrepreneurship Centre, Ramanujan Block',
            'capacity': 80,
            'desc': 'Student entrepreneurs pitch innovative tech and social solutions to alumni founders, venture mentors, and angel investors from Bengaluru and Hyderabad.'
        },
        {
            'title': 'Semiconductor & EV Manufacturing Trends in India',
            'date': date(2027, 2, 5),
            'time': time(14, 30),
            'venue': 'Bhabha Hall, Mechanical & ECE Block',
            'capacity': 90,
            'desc': 'Industry interactive panel exploring the India Semiconductor Mission, electric mobility systems, and core engineering career paths.'
        }
    ]

    event_objs = []
    for ev in events_data:
        event = Event.objects.create(
            title=ev['title'],
            event_date=ev['date'],
            event_time=ev['time'],
            venue=ev['venue'],
            capacity=ev['capacity'],
            description=ev['desc'],
            created_by=admin_profile
        )
        event_objs.append(event)
    print(f"Created {len(event_objs)} Events.")

    # 6. Event Registrations (Demonstrates M:N relationship)
    aarav = student_profiles[0]
    diya = student_profiles[1]
    ananya = alumni_profiles[0]

    EventRegistration.objects.create(user_profile=aarav, event=event_objs[0])
    EventRegistration.objects.create(user_profile=aarav, event=event_objs[1])
    EventRegistration.objects.create(user_profile=diya, event=event_objs[0])
    EventRegistration.objects.create(user_profile=ananya, event=event_objs[0])
    print("Created sample event registrations.")

    # 7. Mentorship Requests (Student -> Alumni)
    MentorshipRequest.objects.create(
        student=aarav,
        alumni=ananya,
        notes='Namaste Ananya Ma\'am! I am a 3rd-year CSE student interested in cloud computing and distributed systems. Could you kindly guide me on system design preparation and campus placement rounds?',
        status='accepted'
    )
    MentorshipRequest.objects.create(
        student=diya,
        alumni=alumni_profiles[1], # Rohit Verma
        notes='Hello Rohit Sir, I am an MBA student specializing in finance. Would love your guidance on fintech product strategy and analytical preparation for management trainee roles.',
        status='pending'
    )
    print("Created sample mentorship requests.")

    # 8. Career Opportunities (Indian Tech & Corporate Hubs)
    CareerOpportunity.objects.create(
        title='Graduate Cloud Software Engineer',
        company='Microsoft India',
        posted_by=ananya,
        opportunity_type='job',
        location='Bengaluru, Karnataka (Hybrid)',
        description='Join Microsoft Core Engineering. Open to fresh B.Tech/M.Tech graduates proficient in C++, Java, or Python with solid knowledge of data structures, algorithms, and computer networks.',
        application_link='https://careers.microsoft.com/v2/global/en/locations/bangalore.html',
        status='approved'
    )
    CareerOpportunity.objects.create(
        title='Summer Fintech Product Management Intern',
        company='Paytm (One97 Communications)',
        posted_by=alumni_profiles[1], # Rohit
        opportunity_type='internship',
        location='Noida / Gurugram, NCR',
        description='2-month paid summer internship for MBA and pre-final year engineering students to work alongside product managers on merchant payment workflows and consumer QR tech.',
        application_link='https://paytm.com/careers/internships',
        status='approved'
    )
    CareerOpportunity.objects.create(
        title='Embedded Systems Trainee Engineer',
        company='Tata Elxsi',
        posted_by=alumni_profiles[2], # Priya Nair
        opportunity_type='job',
        location='Thiruvananthapuram / Pune',
        description='Work on next-generation automotive cockpit and autonomous vehicle hardware. Requires strong command of Embedded C, CAN protocol, and microcontrollers.',
        application_link='https://tataelxsi.com/careers',
        status='approved'
    )
    CareerOpportunity.objects.create(
        title='Bioinformatics Research Associate Intern',
        company='Biocon Biologics',
        posted_by=alumni_profiles[3], # Vikram
        opportunity_type='internship',
        location='Electronic City, Bengaluru',
        description='Assisting our molecular modeling and genomics team in analyzing NGS data pipelines and protein sequencing models.',
        application_link='https://biocon.com/careers/opportunities',
        status='pending'  # In review queue
    )
    print("Created sample career opportunities.")

    # 9. Success Stories (Indian context)
    SuccessStory.objects.create(
        title='From Westbridge Computer Labs to Leading Global Cloud Systems',
        submitted_by=ananya,
        description='Recalling my undergraduate days at Westbridge, the late nights preparing for coding competitions and building projects with friends laid the strongest foundation. To all junior students: master your fundamentals in DBMS, OS, and Data Structures, and never hesitate to ask for mentorship from your seniors!',
        is_active=True
    )
    SuccessStory.objects.create(
        title='Bridging Engineering and Business in India\'s Booming Fintech Revolution',
        submitted_by=alumni_profiles[1], # Rohit
        description='When I transitioned from core technical studies into management at Westbridge, I realized that understanding technology combined with business intuition is a superpower in Indian fintech. Westbridge instilled in us resilience and an entrepreneurial mindset that drives my work every day.',
        is_active=True
    )
    print("Created sample success stories.")

    # 10. Notifications
    Notification.objects.create(
        recipient=aarav,
        message="Ananya Iyer accepted your mentorship request!",
        link='/dashboard/student/'
    )
    Notification.objects.create(
        recipient=admin_profile,
        message="New student registration awaiting approval: Arjun Reddy (WB2025ME105)",
        link='/admin/users/'
    )
    print("Created sample notifications.")

    print("\nDatabase seeding completed successfully with Indian collegiate details!")

if __name__ == '__main__':
    seed_database()
