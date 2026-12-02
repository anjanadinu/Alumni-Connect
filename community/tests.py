from django.test import TestCase, Client
from django.contrib.auth.models import User
from community.models import (
    Department, UserProfile, Event, EventRegistration,
    MentorshipRequest, CareerOpportunity, SuccessStory
)

class AlumniConnectWorkflowsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.dept = Department.objects.create(name="Computer Science & Engineering")

        # Admin user
        self.admin_user = User.objects.create_superuser('admin_test', 'adm@westbridge.edu', 'pass123')
        self.admin_profile = UserProfile.objects.create(
            user=self.admin_user, role='admin', approval_status='approved', department=self.dept
        )

        # Approved Alumnus
        self.alumni_user = User.objects.create_user('ananya_test', 'ananya@test.com', 'pass123', first_name="Ananya", last_name="Iyer")
        self.alumni_profile = UserProfile.objects.create(
            user=self.alumni_user, role='alumni', approval_status='approved',
            department=self.dept, graduation_year=2020, current_job='Senior Cloud Architect', company='Microsoft India'
        )

        # Approved Student
        self.student_user = User.objects.create_user('aarav_test', 'aarav@test.com', 'pass123', first_name="Aarav", last_name="Sharma")
        self.student_profile = UserProfile.objects.create(
            user=self.student_user, role='student', approval_status='approved',
            department=self.dept, student_id='WB2023CS001', course='B.Tech CSE'
        )

        # Pending Student
        self.pending_user = User.objects.create_user('arjun_test', 'arjun@test.com', 'pass123')
        self.pending_profile = UserProfile.objects.create(
            user=self.pending_user, role='student', approval_status='pending',
            department=self.dept, student_id='WB2025ME002'
        )

        # Event
        self.event = Event.objects.create(
            title="Silver Jubilee Alumni Meet 2026", event_date="2026-12-01", event_time="10:00:00",
            venue="APJ Abdul Kalam Auditorium", capacity=50, created_by=self.admin_profile
        )

    def test_public_pages_render(self):
        """Verify public access to home, about, events, success stories, and contact."""
        for url in ['/', '/about/', '/events/', '/success-stories/', '/contact/', '/login/']:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)

    def test_pending_user_cannot_access_member_directory(self):
        """Ensure pending accounts are blocked from member-only directory."""
        self.client.login(username='arjun_test', password='pass123')
        response = self.client.get('/directory/')
        self.assertEqual(response.status_code, 302)  # Redirects away

    def test_approved_student_directory_access_and_fetch_api(self):
        """Approved student can access directory and query Fetch API."""
        self.client.login(username='aarav_test', password='pass123')
        resp = self.client.get('/directory/')
        self.assertEqual(resp.status_code, 200)

        # Test AJAX fetch endpoint
        api_resp = self.client.get('/api/directory/search/?profession=Microsoft')
        self.assertEqual(api_resp.status_code, 200)
        data = api_resp.json()
        self.assertEqual(data['status'], 'success')
        self.assertTrue(data['count'] >= 1)

    def test_mentorship_request_workflow(self):
        """Student sends request, alumnus accepts with contact info."""
        self.client.login(username='aarav_test', password='pass123')
        post_resp = self.client.post(f'/mentorship/request/{self.alumni_profile.id}/', {'notes': 'Seeking advice on cloud careers'})
        self.assertEqual(post_resp.status_code, 302)

        req = MentorshipRequest.objects.get(student=self.student_profile, alumni=self.alumni_profile)
        self.assertEqual(req.status, 'pending')

        # Alumni accepts and sends contact info
        self.client.login(username='ananya_test', password='pass123')
        accept_resp = self.client.post(f'/mentorship/respond/{req.id}/accepted/', {
            'contact_info': 'Email: ananya@test.com, Phone: +91 9845012345'
        })
        self.assertEqual(accept_resp.status_code, 302)

        req.refresh_from_db()
        self.assertEqual(req.status, 'accepted')
        self.assertIn('+91 9845012345', req.contact_info)

    def test_alumni_can_only_edit_delete_own_story(self):
        """Alumni can edit/delete their own story, but are blocked from editing other alumni stories."""
        # Create story by ananya
        story1 = SuccessStory.objects.create(
            submitted_by=self.alumni_profile,
            title="My Cloud Journey",
            description="Journey details"
        )

        # Create second alumnus
        user2 = User.objects.create_user('rohit_test', 'rohit@test.com', 'pass123')
        profile2 = UserProfile.objects.create(user=user2, role='alumni', approval_status='approved')

        # Logged in as user2, try to edit ananya's story -> 403 Forbidden
        self.client.login(username='rohit_test', password='pass123')
        edit_resp = self.client.get(f'/success-stories/edit/{story1.id}/')
        self.assertEqual(edit_resp.status_code, 403)

        del_resp = self.client.get(f'/success-stories/delete/{story1.id}/')
        self.assertEqual(del_resp.status_code, 403)

        # Logged in as ananya, can edit and delete own story
        self.client.login(username='ananya_test', password='pass123')
        edit_resp_owner = self.client.get(f'/success-stories/edit/{story1.id}/')
        self.assertEqual(edit_resp_owner.status_code, 200)

        # Update story
        post_edit = self.client.post(f'/success-stories/edit/{story1.id}/', {
            'title': 'My Updated Cloud Journey',
            'description': 'Updated details'
        })
        self.assertEqual(post_edit.status_code, 302)
        story1.refresh_from_db()
        self.assertEqual(story1.title, 'My Updated Cloud Journey')

        # Delete story
        del_post = self.client.get(f'/success-stories/delete/{story1.id}/')
        self.assertEqual(del_post.status_code, 302)
        self.assertFalse(SuccessStory.objects.filter(id=story1.id).exists())

    def test_event_registration_and_duplicate_prevention(self):
        """User registers for an event, prevents duplicate registrations."""
        self.client.login(username='aarav_test', password='pass123')
        reg_resp = self.client.get(f'/events/{self.event.id}/register/')
        self.assertEqual(reg_resp.status_code, 302)
        self.assertEqual(EventRegistration.objects.filter(user_profile=self.student_profile, event=self.event).count(), 1)

        # Duplicate register attempt shouldn't create duplicate record
        self.client.get(f'/events/{self.event.id}/register/')
        self.assertEqual(EventRegistration.objects.filter(user_profile=self.student_profile, event=self.event).count(), 1)

    def test_career_submission_and_admin_approval(self):
        """Alumni submits post (pending), admin approves (approved)."""
        self.client.login(username='ananya_test', password='pass123')
        self.client.post('/careers/submit/', {
            'opportunity_type': 'job',
            'title': 'Junior Python Developer',
            'company': 'Infosys Limited',
            'location': 'Bengaluru / Hybrid',
            'description': 'Work with Python/Django and cloud services',
            'application_link': 'https://infosys.com/careers'
        })
        career = CareerOpportunity.objects.get(title='Junior Python Developer')
        self.assertEqual(career.status, 'pending')

        # Admin views career management
        self.client.login(username='admin_test', password='pass123')
        admin_careers_resp = self.client.get('/admin/careers/')
        self.assertEqual(admin_careers_resp.status_code, 200)

        # Admin views student directory
        admin_students_resp = self.client.get('/admin/students/')
        self.assertEqual(admin_students_resp.status_code, 200)

        # Admin queries student search API
        admin_search_resp = self.client.get('/api/admin/students/search/?name=Aarav')
        self.assertEqual(admin_search_resp.status_code, 200)
        self.assertEqual(admin_search_resp.json()['status'], 'success')

        # Admin approves career post
        self.client.get(f'/careers/manage/{career.id}/approve/')
        career.refresh_from_db()
        self.assertEqual(career.status, 'approved')

    def test_event_form_past_date_rejected(self):
        """Ensure EventForm rejects past dates and accepts upcoming dates."""
        from datetime import date, timedelta
        from community.forms import EventForm
        
        # Test past date
        past_form = EventForm(data={
            'title': 'Past Reunion',
            'event_date': date.today() - timedelta(days=5),
            'event_time': '10:00:00',
            'venue': 'Main Auditorium',
            'capacity': 100,
            'description': 'Historical event'
        })
        self.assertFalse(past_form.is_valid())
        self.assertIn('event_date', past_form.errors)

        # Test valid upcoming date
        future_form = EventForm(data={
            'title': 'Future Conclave',
            'event_date': date.today() + timedelta(days=10),
            'event_time': '11:00:00',
            'venue': 'Tech Hall',
            'capacity': 150,
            'description': 'Upcoming event'
        })
        self.assertTrue(future_form.is_valid())

    def test_registration_with_custom_username_and_character_restrictions(self):
        """Ensure student and alumni registration accepts custom usernames and rejects invalid characters in email/password."""
        from community.forms import StudentRegistrationForm, AlumniRegistrationForm

        # 1. Test student form with invalid characters in email and password
        bad_student = StudentRegistrationForm(data={
            'full_name': 'Kavita Nair',
            'username': 'kavita nair',  # Spaces not allowed
            'email': 'kavita<invalid>@test.com',  # Invalid characters
            'password': 'bad password with space',  # Spaces not allowed
            'student_id': 'WB2024CS999',
            'department': self.dept.id,
        })
        self.assertFalse(bad_student.is_valid())
        self.assertIn('username', bad_student.errors)
        self.assertIn('email', bad_student.errors)
        self.assertIn('password', bad_student.errors)

        # 2. Test valid student form with custom username
        valid_student = StudentRegistrationForm(data={
            'full_name': 'Kavita Nair',
            'username': 'kavita_nair.24',
            'email': 'kavita.nair@test.com',
            'password': 'SecretPass@2026',
            'student_id': 'WB2024CS999',
            'department': self.dept.id,
            'current_year': '1st Year'
        })
        self.assertTrue(valid_student.is_valid())

        # 3. Post registration through view to verify user creation with chosen username
        resp = self.client.post('/register/student/', data={
            'full_name': 'Kavita Nair',
            'username': 'kavita_nair.24',
            'email': 'kavita.nair@test.com',
            'password': 'SecretPass@2026',
            'student_id': 'WB2024CS999',
            'department': self.dept.id,
            'current_year': '1st Year'
        })
        self.assertEqual(resp.status_code, 302)
        created_user = User.objects.get(username='kavita_nair.24')
        self.assertEqual(created_user.email, 'kavita.nair@test.com')

        # 4. Login using username
        # Approve user first
        created_user.profile.approval_status = 'approved'
        created_user.profile.save()
        login_resp = self.client.post('/login/', data={
            'identifier': 'kavita_nair.24',
            'password': 'SecretPass@2026'
        })
        self.assertEqual(login_resp.status_code, 302)

    def test_rejected_profiles_excluded_and_enrolled_counts_dynamic(self):
        """Ensure rejected students and alumni do not appear in directories and enrolled counts accurately reflect approved members."""
        # Check initial enrolled counts on Admin Dashboard
        self.client.login(username='admin_test', password='pass123')
        resp = self.client.get('/dashboard/admin/')
        # self.student_profile is approved (1), pending_profile is pending (0 approved)
        self.assertEqual(resp.context['total_students'], 1)
        self.assertEqual(resp.context['total_alumni'], 1)

        # Create a student that gets rejected
        rejected_user = User.objects.create_user('rejected_std', 'rej@test.com', 'Pass@123')
        rejected_profile = UserProfile.objects.create(
            user=rejected_user, role='student', approval_status='rejected',
            department=self.dept, student_id='WB2024REJ01'
        )

        # Student Directory should not contain rejected_profile
        std_dir_resp = self.client.get('/admin/students/')
        student_ids_in_dir = [s.id for s in std_dir_resp.context['students_list']]
        self.assertNotIn(rejected_profile.id, student_ids_in_dir)

        # Search API should also not return rejected students
        api_resp = self.client.get('/api/admin/students/search/?name=rejected_std')
        self.assertEqual(api_resp.json()['count'], 0)

        # Alumni Directory should also exclude rejected alumni
        rejected_alum_user = User.objects.create_user('rejected_alm', 'rejalm@test.com', 'Pass@123')
        rejected_alum_profile = UserProfile.objects.create(
            user=rejected_alum_user, role='alumni', approval_status='rejected',
            department=self.dept
        )
        alum_dir_resp = self.client.get('/directory/')
        alumni_ids_in_dir = [al.id for al in alum_dir_resp.context['alumni_list']]
        self.assertNotIn(rejected_alum_profile.id, alumni_ids_in_dir)

        # Verify enrolled counts stay unchanged after rejections
        resp_after_rejections = self.client.get('/dashboard/admin/')
        self.assertEqual(resp_after_rejections.context['total_students'], 1)
        self.assertEqual(resp_after_rejections.context['total_alumni'], 1)
