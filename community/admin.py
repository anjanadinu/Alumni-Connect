from django.contrib import admin
from .models import (
    Department, UserProfile, Event, EventRegistration,
    MentorshipRequest, CareerOpportunity, SuccessStory, Notification
)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'role', 'approval_status', 'department', 'graduation_year', 'student_id')
    list_filter = ('role', 'approval_status', 'department')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email', 'student_id')

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'event_date', 'event_time', 'venue', 'capacity')
    list_filter = ('event_date',)
    search_fields = ('title', 'venue')

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_profile', 'event', 'registered_at')
    list_filter = ('event',)

@admin.register(MentorshipRequest)
class MentorshipRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'alumni', 'status', 'created_at')
    list_filter = ('status',)

@admin.register(CareerOpportunity)
class CareerOpportunityAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'company', 'opportunity_type', 'status', 'posted_by', 'created_at')
    list_filter = ('opportunity_type', 'status')
    search_fields = ('title', 'company')

@admin.register(SuccessStory)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'submitted_by', 'is_active', 'created_at')
    list_filter = ('is_active',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'message', 'is_read', 'created_at')
    list_filter = ('is_read',)
