"""
Database Seeding Script for Westbridge College Alumni Connect.
Creates realistic sample data including:
- 5 Academic Departments
- 1 Administrator account (admin / admin123)
- 4 Verified Alumni accounts
- 3 Student accounts (2 approved, 1 pending)
- 4 College Events & sample registrations
- 3 Mentorship Requests (pending & accepted)
- 4 Career Opportunities (approved & pending)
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
    print("Beginning database seeding...")

    # 1. Departments
    departments_data = [
        ("Department of Computer Science & Engineering", "Computing, Software Engineering, AI & Cyber Security"),
        ("Department of Business Administration", "Finance, Management, Marketing and International Trade"),
        ("Department of Mechanical Engineering", "Robotics, Thermodynamics, and Manufacturing Systems"),
        ("Department of Biological Sciences", "Biotechnology, Genetics, and Molecular Biology"),
        ("Department of Humanities & Media", "Mass Communication, Literature, and Creative Arts"),
    ]

    dept_objs = {}
    for name, desc in departments_data:
        dept, _ = Department.objects.get_or_create(name=name, defaults={'description': desc})
        dept_objs[name] = dept
    print(f"Created/Verified {len(dept_objs)} departments.")

    # 2. Administrator
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@westbridge.edu',
            'first_name': 'Westbridge',
            'last_name': 'Administrator',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
    
    admin_profile, _ = UserProfile.objects.get_or_create(
        user=admin_user,
        defaults={
            'role': 'admin',
            'approval_status': 'approved',
            'department': dept_objs["Department of Computer Science & Engineering"]
        }
    )
    print("Created Admin user: admin (password: admin123)")

    # 3. Alumni Accounts
    alumni_data = [
        {
            'username': 'eleanor_vance',
            'email': 'eleanor.vance@example.com',
            'first_name': 'Eleanor',
            'last_name': 'Vance',
            'dept': dept_objs["Department of Computer Science & Engineering"],
            'year': 2020,
            'job': 'Lead Cloud Architect',
            'company': 'Amazon Web Services',
            'skills': 'Distributed Systems, Python, AWS, Docker, Kubernetes',
            'experience': '6 years designing scalable cloud infrastructure and mentor for young engineers.',
            'interests': 'Cloud computing, Backend systems, Career navigation'
        },
        {
            'username': 'marcus_chen',
            'email': 'marcus.chen@example.com',
            'first_name': 'Marcus',
            'last_name': 'Chen',
            'dept': dept_objs["Department of Business Administration"],
            'year': 2018,
            'job': 'Product Strategy Director',
            'company': 'Finovate Capital',
            'skills': 'Product Management, Agile, Fintech, Venture Capital',
            'experience': '8 years steering fintech products from inception to series B acquisition.',
            'interests': 'Product strategy, Startup pitching, Tech entrepreneurship'
        },
        {
            'username': 'sophia_alvarez',
            'email': 'sophia.alvarez@example.com',
            'first_name': 'Sophia',
            'last_name': 'Alvarez',
            'dept': dept_objs["Department of Mechanical Engineering"],
            'year': 2021,
            'job': 'Robotics Hardware Engineer',
            'company': 'Tesla Automation',
            'skills': 'CAD, ROS, Python, Mechatronics, Embedded C',
            'experience': 'Specializes in autonomous assembly line kinematics and robotic vision.',
            'interests': 'Hardware design, Female engineers in STEM, Robotics'
        },
        {
            'username': 'david_kim',
            'email': 'david.kim@example.com',
            'first_name': 'David',
            'last_name': 'Kim',
            'dept': dept_objs["Department of Biological Sciences"],
            'year': 2019,
            'job': 'Senior Bioinformatics Scientist',
            'company': 'Genomix Therapeutics',
            'skills': 'R, Python, Genomics, Next-Gen Sequencing, Biostatistics',
            'experience': '5+ years analyzing oncological genomic datasets for therapeutic drug pipelines.',
            'interests': 'Computational biology, Graduate school preparation'
        }
    ]

    alumni_profiles = []
    for d in alumni_data:
        u, u_created = User.objects.get_or_create(
            username=d['username'],
            defaults={
                'email': d['email'],
                'first_name': d['first_name'],
                'last_name': d['last_name']
            }
        )
        if u_created:
            u.set_password('alumni123')
            u.save()

        p, _ = UserProfile.objects.get_or_create(
            user=u,
            defaults={
                'role': 'alumni',
                'approval_status': 'approved',
                'department': d['dept'],
                'graduation_year': d['year'],
                'current_job': d['job'],
                'company': d['company'],
                'skills': d['skills'],
                'experience': d['experience'],
                'interests': d['interests']
            }
        )
        alumni_profiles.append(p)
    print(f"Created {len(alumni_profiles)} Alumni accounts (password: alumni123)")

    # 4. Student Accounts
    student_data = [
        {
            'username': 'aarav_sharma',
            'email': 'aarav.sharma@westbridge.edu',
            'first_name': 'Aarav',
            'last_name': 'Sharma',
            'dept': dept_objs["Department of Computer Science & Engineering"],
            'student_id': 'WB2023CS01',
            'course': 'B.Tech Computer Science',
            'year': '3rd Year',
            'status': 'approved'
        },
        {
            'username': 'chloe_taylor',
            'email': 'chloe.taylor@westbridge.edu',
            'first_name': 'Chloe',
            'last_name': 'Taylor',
            'dept': dept_objs["Department of Business Administration"],
            'student_id': 'WB2024BA45',
            'course': 'BBA Financial Markets',
            'year': '2nd Year',
            'status': 'approved'
        },
        {
            'username': 'liam_wright',
            'email': 'liam.wright@westbridge.edu',
            'first_name': 'Liam',
            'last_name': 'Wright',
            'dept': dept_objs["Department of Mechanical Engineering"],
            'student_id': 'WB2025ME88',
            'course': 'B.Tech Robotics',
            'year': '1st Year',
            'status': 'pending'  # Demonstrates admin approval queue
        }
    ]

    student_profiles = []
    for s in student_data:
        u, u_created = User.objects.get_or_create(
            username=s['username'],
            defaults={
                'email': s['email'],
                'first_name': s['first_name'],
                'last_name': s['last_name']
            }
        )
        if u_created:
            u.set_password('student123')
            u.save()

        p, _ = UserProfile.objects.get_or_create(
            user=u,
            defaults={
                'role': 'student',
                'approval_status': s['status'],
                'department': s['dept'],
                'student_id': s['student_id'],
                'course': s['course'],
                'current_year': s['year']
            }
        )
        student_profiles.append(p)
    print(f"Created {len(student_profiles)} Student accounts (password: student123)")

    # 5. College Events
    events_data = [
        {
            'title': 'Annual Westbridge Alumni Reunion & Dinner 2026',
            'date': date(2026, 12, 15),
            'time': time(18, 30),
            'venue': 'Grand Westbridge Memorial Hall',
            'capacity': 150,
            'desc': 'Our premier annual collegiate celebration bringing together graduates across all decades. Enjoy dinner, keynote panels, and institutional awards.'
        },
        {
            'title': 'AI & Tech Industry Leadership Symposium',
            'date': date(2026, 12, 22),
            'time': time(14, 0),
            'venue': 'Auditorium B & Live Stream',
            'capacity': 100,
            'desc': 'Distinguished tech alumni lead discussions on generative AI, distributed systems, and emerging technical careers.'
        },
        {
            'title': 'Venture Pitch & Startup Showcase',
            'date': date(2027, 1, 10),
            'time': time(10, 0),
            'venue': 'Innovation Hub Seminar Room 4',
            'capacity': 60,
            'desc': 'Student founders pitch innovative enterprise ideas to alumni investors and venture capital partners.'
        },
        {
            'title': 'Engineering Careers in Renewable Energy',
            'date': date(2027, 1, 28),
            'time': time(15, 30),
            'venue': 'Engineering Quad Lecture Theater 2',
            'capacity': 80,
            'desc': 'Explore mechanical and electrical engineering opportunities in clean-tech, electric vehicles, and green energy grids.'
        }
    ]

    event_objs = []
    for ev in events_data:
        event, _ = Event.objects.get_or_create(
            title=ev['title'],
            defaults={
                'event_date': ev['date'],
                'event_time': ev['time'],
                'venue': ev['venue'],
                'capacity': ev['capacity'],
                'description': ev['desc'],
                'created_by': admin_profile
            }
        )
        event_objs.append(event)
    print(f"Created {len(event_objs)} Events.")

    # 6. Event Registrations (Demonstrates M:N relationship via junction table)
    aarav = student_profiles[0]
    chloe = student_profiles[1]
    eleanor = alumni_profiles[0]

    EventRegistration.objects.get_or_create(user_profile=aarav, event=event_objs[0])
    EventRegistration.objects.get_or_create(user_profile=aarav, event=event_objs[1])
    EventRegistration.objects.get_or_create(user_profile=chloe, event=event_objs[0])
    EventRegistration.objects.get_or_create(user_profile=eleanor, event=event_objs[0])
    print("Created sample event registrations.")

    # 7. Mentorship Requests (Student -> Alumni)
    MentorshipRequest.objects.get_or_create(
        student=aarav,
        alumni=eleanor,
        defaults={
            'notes': 'Hi Eleanor! I would love to get your advice on distributed cloud architecture and how to prepare for backend software engineering roles.',
            'status': 'accepted'
        }
    )
    MentorshipRequest.objects.get_or_create(
        student=chloe,
        alumni=alumni_profiles[1], # Marcus Chen
        defaults={
            'notes': 'Dear Marcus, I am an aspiring product manager in my second year. Could you share insights on preparing for associate PM recruitment?',
            'status': 'pending'
        }
    )
    print("Created sample mentorship requests.")

    # 8. Career Opportunities
    CareerOpportunity.objects.get_or_create(
        title='Graduate Cloud Software Engineer',
        company='Amazon Web Services',
        defaults={
            'posted_by': eleanor,
            'opportunity_type': 'job',
            'location': 'Seattle / Remote',
            'description': 'Join the AWS core compute team. Seeking enthusiastic graduates proficient in Python, Go, or Java with fundamentals in OS and networking.',
            'application_link': 'https://amazon.jobs/en/jobs/westbridge-cloud-2026',
            'status': 'approved'
        }
    )
    CareerOpportunity.objects.get_or_create(
        title='Summer Fintech Product Analyst Intern',
        company='Finovate Capital',
        defaults={
            'posted_by': alumni_profiles[1], # Marcus
            'opportunity_type': 'internship',
            'location': 'New York / Hybrid',
            'description': '3-month paid summer internship working on quantitative market research, product roadmaps, and fintech user onboarding analysis.',
            'application_link': 'https://finovate.io/careers/internships',
            'status': 'approved'
        }
    )
    CareerOpportunity.objects.get_or_create(
        title='Robotics Mechatronics Intern',
        company='Tesla Automation',
        defaults={
            'posted_by': alumni_profiles[2], # Sophia
            'opportunity_type': 'internship',
            'location': 'Austin, TX',
            'description': 'Hands-on internship assisting mechanical automation engineers with CAD design and testing prototype actuators.',
            'application_link': 'https://tesla.com/careers/robotics-intern',
            'status': 'pending'  # In review queue
        }
    )
    print("Created sample career opportunities.")

    # 9. Success Stories
    SuccessStory.objects.get_or_create(
        title='From Westbridge Lab Experiments to Global Cloud Infrastructure',
        submitted_by=eleanor,
        defaults={
            'description': 'Looking back at my undergraduate days at Westbridge, the collaborative culture in the computer lab gave me the foundation to tackle complex systems. To current students: focus on core fundamentals and never hesitate to build side projects!',
            'is_active': True
        }
    )
    SuccessStory.objects.get_or_create(
        title='Navigating the FinTech Landscape with a Multidisciplinary Mindset',
        submitted_by=alumni_profiles[1],
        defaults={
            'description': 'My time at the Business school taught me that understanding technology is just as crucial as financial acumen. Cross-disciplinary learning is what set me apart when pitching our first venture.',
            'is_active': True
        }
    )
    print("Created sample success stories.")

    # 10. Notifications
    Notification.objects.get_or_create(
        recipient=aarav,
        message="Eleanor Vance accepted your mentorship request!",
        defaults={'link': '/dashboard/student/'}
    )
    Notification.objects.get_or_create(
        recipient=admin_profile,
        message="New student registration awaiting approval: Liam Wright (WB2025ME88)",
        defaults={'link': '/admin/users/'}
    )
    print("Created sample notifications.")

    print("\nDatabase seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
