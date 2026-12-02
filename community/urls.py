from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('events/', views.events_public_view, name='events_public'),
    path('events/<int:event_id>/', views.event_detail_view, name='event_detail'),
    path('success-stories/', views.success_stories_public_view, name='success_stories_public'),
    path('contact/', views.contact_view, name='contact'),

    # Authentication & Registration
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/student/', views.register_student_view, name='register_student'),
    path('register/alumni/', views.register_alumni_view, name='register_alumni'),
    path('dashboard/', views.dashboard_redirect_view, name='dashboard_redirect'),

    # Dashboards
    path('dashboard/student/', views.student_dashboard_view, name='student_dashboard'),
    path('dashboard/alumni/', views.alumni_dashboard_view, name='alumni_dashboard'),
    path('dashboard/admin/', views.admin_dashboard_view, name='admin_dashboard'),

    # Profile Edit
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),

    # Alumni Directory & Fetch API Search
    path('directory/', views.alumni_directory_view, name='alumni_directory'),
    path('api/directory/search/', views.directory_search_api, name='directory_search_api'),

    # Admin Student Directory & API
    path('admin/students/', views.admin_student_directory_view, name='admin_student_directory'),
    path('api/admin/students/search/', views.admin_student_search_api, name='admin_student_search_api'),

    # Mentorship Workflow
    path('mentorship/request/<int:alumni_id>/', views.request_mentorship_view, name='request_mentorship'),
    path('mentorship/respond/<int:request_id>/<str:action>/', views.respond_mentorship_view, name='respond_mentorship'),

    # Career Opportunities
    path('careers/', views.career_opportunities_view, name='career_opportunities'),
    path('careers/submit/', views.submit_career_view, name='submit_career'),
    path('careers/manage/<int:career_id>/<str:action>/', views.manage_career_view, name='manage_career'),

    # Event Registration & Management
    path('events/<int:event_id>/register/', views.event_register_view, name='event_register'),
    path('events/<int:event_id>/cancel/', views.event_cancel_view, name='event_cancel'),
    path('admin/events/create/', views.admin_event_create_view, name='admin_event_create'),
    path('admin/events/<int:event_id>/delete/', views.admin_event_delete_view, name='admin_event_delete'),

    # Success Stories
    path('success-stories/submit/', views.submit_success_story_view, name='submit_success_story'),
    path('success-stories/edit/<int:story_id>/', views.edit_success_story_view, name='edit_success_story'),
    path('success-stories/delete/<int:story_id>/', views.delete_success_story_view, name='delete_success_story'),
    path('admin/stories/<int:story_id>/delete/', views.admin_delete_story_view, name='admin_delete_story'),

    # Admin Management
    path('admin/users/', views.admin_user_management_view, name='admin_user_management'),
    path('admin/users/<int:profile_id>/<str:action>/', views.admin_user_action_view, name='admin_user_action'),
    path('admin/careers/', views.admin_career_management_view, name='admin_career_management'),
    path('admin/departments/', views.admin_department_management_view, name='admin_department_management'),
    path('admin/departments/delete/<int:dept_id>/', views.admin_department_delete_view, name='admin_department_delete'),
    path('admin/mentorship/', views.admin_mentorship_monitoring_view, name='admin_mentorship_monitoring'),

    # Notifications
    path('notifications/read/<int:notification_id>/', views.mark_notification_read_view, name='mark_notification_read'),
    path('notifications/read-all/', views.mark_all_notifications_read_view, name='mark_all_notifications_read'),
]
