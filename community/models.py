from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

# ==============================================================================
# ALUMNI CONNECT - DATABASE MODELS
# Westbridge College Community System
# Satisfies DBMS and Full-Stack Project Specifications:
# 1. Department (1:M with UserProfile)
# 2. UserProfile (1:1 with Django User, 1:M with EventRegistration, MentorshipRequest, etc.)
# 3. Event (1:M with EventRegistration, created_by admin UserProfile)
# 4. EventRegistration (M:N junction between UserProfile and Event with unique constraint)
# 5. MentorshipRequest (Two FKs to UserProfile: student and alumni)
# 6. CareerOpportunity (FK to alumni UserProfile; admin approval workflow)
# 7. SuccessStory (FK to alumni UserProfile; public visibility with moderation)
# 8. Notification (FK to recipient UserProfile)
# ==============================================================================

class Department(models.Model):
    """
    Stores academic departments of Westbridge College.
    Demonstrates: UNIQUE constraint on name, 1:M relationship with profiles.
    """
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default='')

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """
    Extends Django's built-in User model with role-specific alumni & student data.
    Demonstrates: 1:1 with User, FK to Department, DEFAULT values, and role segregation.
    """
    ROLE_CHOICES = [
        ('student', 'Current Student'),
        ('alumni', 'Alumni'),
        ('admin', 'Administrator'),
    ]

    APPROVAL_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='pending')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles')
    
    # Student specific fields
    student_id = models.CharField(max_length=30, blank=True, null=True, unique=True)
    course = models.CharField(max_length=120, blank=True, default='')
    current_year = models.CharField(max_length=20, blank=True, default='')  # e.g., "1st Year", "2nd Year"

    # Alumni specific fields
    graduation_year = models.PositiveIntegerField(blank=True, null=True)
    current_job = models.CharField(max_length=120, blank=True, default='')
    company = models.CharField(max_length=120, blank=True, default='')
    experience = models.TextField(blank=True, default='')
    skills = models.CharField(max_length=255, blank=True, default='')
    interests = models.CharField(max_length=255, blank=True, default='')

    # Profile photo (optional image or avatar URL/file upload)
    photo = models.FileField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # Check constraint: graduation year should be reasonable if provided
            models.CheckConstraint(
                condition=models.Q(graduation_year__isnull=True) | models.Q(graduation_year__gte=1950, graduation_year__lte=2100),
                name='valid_graduation_year_range'
            )
        ]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()}) - {self.approval_status}"

    @property
    def is_approved(self):
        return self.approval_status == 'approved'


class Event(models.Model):
    """
    Events organized by college administrators.
    Demonstrates: 1:M with registrations, CHECK constraint on capacity.
    """
    title = models.CharField(max_length=200)
    event_date = models.DateField()
    event_time = models.TimeField()
    venue = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    capacity = models.PositiveIntegerField(default=100, validators=[MinValueValidator(1)])
    image = models.FileField(upload_to='events/', blank=True, null=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_events')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['event_date', 'event_time']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__gt=0),
                name='event_capacity_positive'
            )
        ]

    def __str__(self):
        return f"{self.title} on {self.event_date}"

    @property
    def registered_count(self):
        return self.registrations.count()

    @property
    def is_full(self):
        return self.registered_count >= self.capacity


class EventRegistration(models.Model):
    """
    Junction table implementing the Many-to-Many (M:N) relationship between UserProfile and Event.
    Demonstrates: Compound UNIQUE constraint to prevent duplicate registrations, 2NF compliance.
    """
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='event_registrations')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user_profile', 'event')
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.user_profile.user.username} registered for {self.event.title}"


class MentorshipRequest(models.Model):
    """
    Mentorship request sent from a student UserProfile to an alumni UserProfile.
    Demonstrates: Two separate Foreign Keys to the same table (UserProfile) with custom related_names.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_mentorship_requests')
    alumni = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='received_mentorship_requests')
    notes = models.TextField(blank=True, default='')
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    contact_info = models.TextField(blank=True, default='')  # Email, Phone, LinkedIn, or Meeting Link shared by alumni
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Request from {self.student.user.username} to {self.alumni.user.username} ({self.status})"


class CareerOpportunity(models.Model):
    """
    Job and Internship opportunities posted by approved alumni and moderated by admin.
    """
    OPPORTUNITY_TYPES = [
        ('job', 'Full-time Job'),
        ('internship', 'Internship'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    posted_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='career_posts')
    opportunity_type = models.CharField(max_length=20, choices=OPPORTUNITY_TYPES, default='job')
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True, default='Remote / Hybrid')
    description = models.TextField()
    application_link = models.URLField(max_length=300)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} at {self.company} ({self.get_opportunity_type_display()})"


class SuccessStory(models.Model):
    """
    Alumni success stories published directly for public viewing, with admin moderation.
    """
    submitted_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='stories')
    title = models.CharField(max_length=200)
    description = models.TextField()
    photo = models.FileField(upload_to='stories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} by {self.submitted_by.user.get_full_name() or self.submitted_by.user.username}"


class Notification(models.Model):
    """
    Simple database-backed notification system for dashboard bell icon.
    """
    recipient = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=200, blank=True, default='')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"To {self.recipient.user.username}: {self.message[:30]}..."
