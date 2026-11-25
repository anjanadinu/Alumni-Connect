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
        self.alumni_user = User.objects.create_user('alumni_test', 'alumni@test.com', 'pass123', first_name="John", last_name="Doe")
        self.alumni_profile = UserProfile.objects.create(
            user=self.alumni_user, role='alumni', approval_status='approved',
            department=self.dept, graduation_year=2021, current_job='Software Engineer', company='Tech Corp'
        )

        # Approved Student
        self.student_user = User.objects.create_user('student_test', 'student@test.com', 'pass123', first_name="Jane", last_name="Smith")
        self.student_profile = UserProfile.objects.create(
            user=self.student_user, role='student', approval_status='approved',
            department=self.dept, student_id='STU001', course='B.Tech CS'
        )

        # Pending Student
        self.pending_user = User.objects.create_user('pending_test', 'pending@test.com', 'pass123')
        self.pending_profile = UserProfile.objects.create(
            user=self.pending_user, role='student', approval_status='pending',
            department=self.dept, student_id='STU002'
        )

        # Event
        self.event = Event.objects.create(
            title="Tech Summit 2026", event_date="2026-12-01", event_time="10:00:00",
            venue="Main Hall", capacity=50, created_by=self.admin_profile
        )

    def test_public_pages_render(self):
        """Verify public access to home, about, events, success stories, and contact."""
        for url in ['/', '/about/', '/events/', '/success-stories/', '/contact/', '/login/']:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)

    def test_pending_user_cannot_access_member_directory(self):
        """Ensure pending accounts are blocked from member-only directory."""
        self.client.login(username='pending_test', password='pass123')
        response = self.client.get('/directory/')
        self.assertEqual(response.status_code, 302)  # Redirects away

    def test_approved_student_directory_access_and_fetch_api(self):
        """Approved student can access directory and query Fetch API."""
        self.client.login(username='student_test', password='pass123')
        resp = self.client.get('/directory/')
        self.assertEqual(resp.status_code, 200)

        # Test AJAX fetch endpoint
        api_resp = self.client.get('/api/directory/search/?profession=Tech')
        self.assertEqual(api_resp.status_code, 200)
        data = api_resp.json()
        self.assertEqual(data['status'], 'success')
        self.assertTrue(data['count'] >= 1)

    def test_mentorship_request_workflow(self):
        """Student sends request, alumnus accepts."""
        self.client.login(username='student_test', password='pass123')
        post_resp = self.client.post(f'/mentorship/request/{self.alumni_profile.id}/', {'notes': 'Seeking advice'})
        self.assertEqual(post_resp.status_code, 302)

        req = MentorshipRequest.objects.get(student=self.student_profile, alumni=self.alumni_profile)
        self.assertEqual(req.status, 'pending')

        # Alumni accepts
        self.client.login(username='alumni_test', password='pass123')
        accept_resp = self.client.get(f'/mentorship/respond/{req.id}/accepted/')
        self.assertEqual(accept_resp.status_code, 302)

        req.refresh_from_db()
        self.assertEqual(req.status, 'accepted')

    def test_event_registration_and_duplicate_prevention(self):
        """User registers for an event, prevents duplicate registrations."""
        self.client.login(username='student_test', password='pass123')
        reg_resp = self.client.get(f'/events/{self.event.id}/register/')
        self.assertEqual(reg_resp.status_code, 302)
        self.assertEqual(EventRegistration.objects.filter(user_profile=self.student_profile, event=self.event).count(), 1)

        # Duplicate register attempt shouldn't create duplicate record
        self.client.get(f'/events/{self.event.id}/register/')
        self.assertEqual(EventRegistration.objects.filter(user_profile=self.student_profile, event=self.event).count(), 1)

    def test_career_submission_and_admin_approval(self):
        """Alumni submits post (pending), admin approves (approved)."""
        self.client.login(username='alumni_test', password='pass123')
        self.client.post('/careers/submit/', {
            'opportunity_type': 'job',
            'title': 'Junior Python Developer',
            'company': 'Innovate Inc',
            'location': 'Remote',
            'description': 'Work with Python/Django',
            'application_link': 'https://innovate.inc/apply'
        })
        career = CareerOpportunity.objects.get(title='Junior Python Developer')
        self.assertEqual(career.status, 'pending')

        # Admin approves
        self.client.login(username='admin_test', password='pass123')
        self.client.get(f'/careers/manage/{career.id}/approve/')
        career.refresh_from_db()
        self.assertEqual(career.status, 'approved')
