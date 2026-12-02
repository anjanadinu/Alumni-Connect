from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q, Count
from django.core.paginator import Paginator
import json

from .models import (
    Department, UserProfile, Event, EventRegistration,
    MentorshipRequest, CareerOpportunity, SuccessStory, Notification
)
from .forms import (
    StudentRegistrationForm, AlumniRegistrationForm, ProfileEditForm,
    CareerOpportunityForm, SuccessStoryForm, EventForm, DepartmentForm
)

# ==============================================================================
# HELPER FUNCTIONS & DECORATORS
# ==============================================================================

def get_user_profile(user):
    """Safely retrieves UserProfile or None."""
    if not user.is_authenticated:
        return None
    return getattr(user, 'profile', None)

def require_approved_member(view_func):
    """
    Decorator enforcing that the user is logged in, has a profile, and is APPROVED.
    Administrators (is_staff or role='admin') are always allowed.
    """
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('login')
        
        profile = get_user_profile(request.user)
        if request.user.is_superuser or (profile and profile.role == 'admin'):
            return view_func(request, *args, **kwargs)

        if not profile or profile.approval_status != 'approved':
            messages.error(request, "Your account is pending administrator approval or has been restricted.")
            return redirect('login')

        return view_func(request, *args, **kwargs)
    return _wrapped_view

def require_admin(view_func):
    """Decorator requiring administrator role or superuser status."""
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in with administrator credentials.")
            return redirect('login')
        profile = get_user_profile(request.user)
        if not (request.user.is_superuser or (profile and profile.role == 'admin')):
            return HttpResponseForbidden("Access restricted to administrators.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def create_notification(recipient, message, link=""):
    """Helper to create persistent dashboard notifications."""
    if recipient:
        Notification.objects.create(recipient=recipient, message=message, link=link)

# ==============================================================================
# PUBLIC PAGES
# ==============================================================================

def home_view(request):
    """
    Homepage with Hero section, About preview, Key features,
    Upcoming events preview, and Alumni success stories preview.
    """
    upcoming_events = Event.objects.all()[:3]
    recent_stories = SuccessStory.objects.filter(is_active=True)[:3]
    return render(request, 'community/home.html', {
        'upcoming_events': upcoming_events,
        'recent_stories': recent_stories,
    })

def about_view(request):
    """Public About Us page with college vision and mission."""
    return render(request, 'community/about.html')

def events_public_view(request):
    """Publicly viewable list of all upcoming events."""
    events = Event.objects.all()
    user_registered_event_ids = []
    profile = get_user_profile(request.user)
    if profile:
        user_registered_event_ids = EventRegistration.objects.filter(
            user_profile=profile
        ).values_list('event_id', flat=True)

    return render(request, 'community/events.html', {
        'events': events,
        'user_registered_event_ids': list(user_registered_event_ids),
        'profile': profile,
    })

def event_detail_view(request, event_id):
    """Event detail page."""
    event = get_object_or_404(Event, id=event_id)
    profile = get_user_profile(request.user)
    is_registered = False
    if profile:
        is_registered = EventRegistration.objects.filter(user_profile=profile, event=event).exists()

    registrations = None
    if request.user.is_authenticated and (request.user.is_superuser or (profile and profile.role == 'admin')):
        registrations = EventRegistration.objects.filter(event=event).select_related(
            'user_profile__user', 'user_profile__department'
        ).order_by('-registered_at')

    return render(request, 'community/event_detail.html', {
        'event': event,
        'profile': profile,
        'is_registered': is_registered,
        'registrations': registrations,
    })

def success_stories_public_view(request):
    """Public list of alumni success stories."""
    stories = SuccessStory.objects.filter(is_active=True)
    return render(request, 'community/success_stories.html', {
        'stories': stories,
    })

def contact_view(request):
    """Fictional contact information only (no form or table as per specification)."""
    return render(request, 'community/contact.html')

# ==============================================================================
# AUTHENTICATION & REGISTRATION
# ==============================================================================

def login_view(request):
    """Common login page for Students, Alumni and Administrators."""
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password', '')

        # Allow login by email or username
        user = None
        if '@' in identifier:
            try:
                user_obj = User.objects.get(email__iexact=identifier)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None
        else:
            user = authenticate(request, username=identifier, password=password)

        if user is not None:
            profile = get_user_profile(user)
            # Admin accounts bypass pending status check
            if user.is_superuser or (profile and profile.role == 'admin'):
                login(request, user)
                messages.success(request, f"Welcome back, Administrator {user.username}!")
                return redirect('admin_dashboard')

            if profile:
                if profile.approval_status == 'pending':
                    messages.warning(request, "Your registration is still pending administrator approval. Please check back later.")
                    return render(request, 'community/login.html')
                elif profile.approval_status == 'rejected':
                    messages.error(request, "Your registration has been rejected by the administrator. Contact admissions for support.")
                    return render(request, 'community/login.html')

                # Approved member
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
                return redirect('dashboard_redirect')
            else:
                # Normal user without profile (fallback)
                login(request, user)
                return redirect('home')
        else:
            messages.error(request, "Invalid email/username or password. Please try again.")

    return render(request, 'community/login.html')

def logout_view(request):
    """Logs out the active user."""
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')

def register_student_view(request):
    """Student registration: starts in Pending approval status."""
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            full_name = form.cleaned_data['full_name']
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            student_id = form.cleaned_data['student_id']
            department = form.cleaned_data['department']
            course = form.cleaned_data['course']
            current_year = form.cleaned_data['current_year']
            photo = form.cleaned_data.get('photo')

            names = full_name.split(' ', 1)
            first_name = names[0]
            last_name = names[1] if len(names) > 1 else ''

            # Create User with user-chosen username
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # Create UserProfile in 'pending' status
            profile = UserProfile.objects.create(
                user=user,
                role='student',
                approval_status='pending',
                department=department,
                student_id=student_id,
                course=course,
                current_year=current_year,
                photo=photo
            )

            # Notify admins
            admin_profiles = UserProfile.objects.filter(role='admin')
            for adm in admin_profiles:
                create_notification(adm, f"New student registration awaiting approval: {full_name} ({student_id})", "/admin/users/")

            messages.success(request, "Registration submitted successfully! Your account is pending administrator approval.")
            return redirect('login')
    else:
        form = StudentRegistrationForm()

    return render(request, 'community/register_student.html', {'form': form})

def register_alumni_view(request):
    """Alumni registration: starts in Pending approval status."""
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        form = AlumniRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            full_name = form.cleaned_data['full_name']
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            department = form.cleaned_data['department']
            course = form.cleaned_data['course']
            graduation_year = form.cleaned_data['graduation_year']
            current_job = form.cleaned_data['current_job']
            company = form.cleaned_data['company']
            experience = form.cleaned_data['experience']
            skills = form.cleaned_data['skills']
            interests = form.cleaned_data['interests']
            photo = form.cleaned_data.get('photo')

            names = full_name.split(' ', 1)
            first_name = names[0]
            last_name = names[1] if len(names) > 1 else ''

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            profile = UserProfile.objects.create(
                user=user,
                role='alumni',
                approval_status='pending',
                department=department,
                course=course,
                graduation_year=graduation_year,
                current_job=current_job,
                company=company,
                experience=experience,
                skills=skills,
                interests=interests,
                photo=photo
            )

            # Notify admins
            admin_profiles = UserProfile.objects.filter(role='admin')
            for adm in admin_profiles:
                create_notification(adm, f"New alumni registration awaiting approval: {full_name} (Class of {graduation_year})", "/admin/users/")

            messages.success(request, "Registration submitted! Your alumni account is pending administrator verification.")
            return redirect('login')
    else:
        form = AlumniRegistrationForm()

    return render(request, 'community/register_alumni.html', {'form': form})

# ==============================================================================
# DASHBOARDS & REDIRECTION
# ==============================================================================

@login_required
def dashboard_redirect_view(request):
    """Directs logged in users to their role-specific dashboard."""
    profile = get_user_profile(request.user)
    if request.user.is_superuser or (profile and profile.role == 'admin'):
        return redirect('admin_dashboard')
    if not profile or profile.approval_status != 'approved':
        messages.warning(request, "Your account is not approved yet.")
        return redirect('home')
    if profile.role == 'student':
        return redirect('student_dashboard')
    elif profile.role == 'alumni':
        return redirect('alumni_dashboard')
    return redirect('home')

@require_approved_member
def student_dashboard_view(request):
    """
    Student Dashboard:
    - My Profile
    - Explore Alumni quick link
    - My Mentorship Requests
    - Career Opportunities
    - Upcoming Events & My Event Registrations
    - Notifications
    """
    profile = get_user_profile(request.user)
    if profile.role != 'student' and not request.user.is_superuser:
        return redirect('dashboard_redirect')

    mentorship_requests = MentorshipRequest.objects.filter(student=profile)
    approved_careers = CareerOpportunity.objects.filter(status='approved')[:4]
    upcoming_events = Event.objects.all()[:4]
    my_registrations = EventRegistration.objects.filter(user_profile=profile)
    notifications = Notification.objects.filter(recipient=profile)
    unread_notifications_count = notifications.filter(is_read=False).count()

    return render(request, 'community/student_dashboard.html', {
        'profile': profile,
        'mentorship_requests': mentorship_requests,
        'approved_careers': approved_careers,
        'upcoming_events': upcoming_events,
        'my_registrations': my_registrations,
        'notifications': notifications[:10],
        'unread_count': unread_notifications_count,
    })

@require_approved_member
def alumni_dashboard_view(request):
    """
    Alumni Dashboard:
    - My Profile
    - Alumni Directory quick link
    - Mentorship Requests (Received)
    - Career Opportunities (Submitted by this alumni)
    - Submit Success Story
    - Upcoming Events & My Registrations
    - Notifications
    """
    profile = get_user_profile(request.user)
    if profile.role != 'alumni' and not request.user.is_superuser:
        return redirect('dashboard_redirect')

    received_requests = MentorshipRequest.objects.filter(alumni=profile)
    my_career_posts = CareerOpportunity.objects.filter(posted_by=profile)
    my_stories = SuccessStory.objects.filter(submitted_by=profile)
    upcoming_events = Event.objects.all()[:4]
    my_registrations = EventRegistration.objects.filter(user_profile=profile)
    notifications = Notification.objects.filter(recipient=profile)
    unread_notifications_count = notifications.filter(is_read=False).count()

    return render(request, 'community/alumni_dashboard.html', {
        'profile': profile,
        'received_requests': received_requests,
        'my_career_posts': my_career_posts,
        'my_stories': my_stories,
        'upcoming_events': upcoming_events,
        'my_registrations': my_registrations,
        'notifications': notifications[:10],
        'unread_count': unread_notifications_count,
    })

@require_admin
def admin_dashboard_view(request):
    """
    Admin Dashboard:
    - Overview counts (Students, Alumni, Pending approvals, Events, Career posts)
    - Quick actions to User Management, Department Management, Event Management, etc.
    """
    profile = get_user_profile(request.user)
    # Only approved students count towards "Enrolled Students"
    total_students = UserProfile.objects.filter(role='student', approval_status='approved').count()
    # Only approved alumni count towards "Verified Alumni"
    total_alumni = UserProfile.objects.filter(role='alumni', approval_status='approved').count()
    pending_users = UserProfile.objects.filter(approval_status='pending').count()
    total_events = Event.objects.count()
    pending_careers = CareerOpportunity.objects.filter(status='pending').count()
    total_stories = SuccessStory.objects.count()

    recent_pending_users = UserProfile.objects.filter(approval_status='pending').order_by('-created_at')[:6]
    recent_pending_careers = CareerOpportunity.objects.filter(status='pending').order_by('-created_at')[:6]
    notifications = Notification.objects.filter(recipient=profile) if profile else []
    unread_count = notifications.filter(is_read=False).count() if profile else 0

    return render(request, 'community/admin_dashboard.html', {
        'profile': profile,
        'total_students': total_students,
        'total_alumni': total_alumni,
        'pending_users': pending_users,
        'total_events': total_events,
        'pending_careers': pending_careers,
        'total_stories': total_stories,
        'recent_pending_users': recent_pending_users,
        'recent_pending_careers': recent_pending_careers,
        'notifications': notifications[:10] if profile else [],
        'unread_count': unread_count,
    })

# ==============================================================================
# PROFILE EDIT
# ==============================================================================

@require_approved_member
def profile_edit_view(request):
    """Allow students and alumni to edit their own profile without admin approval."""
    profile = get_user_profile(request.user)
    if not profile:
        return redirect('home')

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            user = request.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('dashboard_redirect')
    else:
        form = ProfileEditForm(instance=profile)

    return render(request, 'community/profile_edit.html', {
        'form': form,
        'profile': profile,
    })

# ==============================================================================
# ALUMNI & STUDENT DIRECTORIES (FETCH API & VIEWS)
# ==============================================================================

@require_admin
def admin_student_directory_view(request):
    """
    Dedicated Student Directory for Administrators.
    Displays only approved student profiles. Excludes pending and rejected profiles.
    """
    departments = Department.objects.all()
    # Show only approved student profiles in directory
    students_list = UserProfile.objects.filter(role='student', approval_status='approved').select_related('user', 'department').order_by('-created_at')
    
    return render(request, 'community/admin_student_directory.html', {
        'departments': departments,
        'students_list': students_list,
    })

@require_admin
def admin_student_search_api(request):
    """
    Fetch API asynchronous endpoint for student directory search.
    Enables administrators to filter approved students by name, department, roll number, and course.
    """
    name_query = request.GET.get('name', '').strip()
    dept_id = request.GET.get('department', '').strip()
    status_query = request.GET.get('status', '').strip()
    year_query = request.GET.get('year', '').strip()

    # Show only approved student profiles in directory
    qs = UserProfile.objects.filter(role='student', approval_status='approved').select_related('user', 'department')

    if name_query:
        qs = qs.filter(
            Q(user__first_name__icontains=name_query) |
            Q(user__last_name__icontains=name_query) |
            Q(user__username__icontains=name_query) |
            Q(student_id__icontains=name_query) |
            Q(course__icontains=name_query)
        )
    if dept_id:
        qs = qs.filter(department_id=dept_id)
    if status_query == 'approved':
        qs = qs.filter(approval_status='approved')
    if year_query:
        qs = qs.filter(current_year__icontains=year_query)

    results = []
    for s in qs:
        results.append({
            'id': s.id,
            'name': s.user.get_full_name() or s.user.username,
            'username': s.user.username,
            'email': s.user.email,
            'student_id': s.student_id or 'N/A',
            'department': s.department.name if s.department else 'N/A',
            'course': s.course or 'N/A',
            'current_year': s.current_year or 'N/A',
            'approval_status': s.approval_status,
            'approval_display': s.get_approval_status_display(),
            'photo_url': s.photo.url if s.photo else '',
            'created_at': s.created_at.strftime("%b %d, %Y"),
        })

    return JsonResponse({'status': 'success', 'count': len(results), 'students': results})

@require_approved_member
def alumni_directory_view(request):
    """
    Private alumni directory accessible only to approved members.
    Filterable by name, department, graduation year, and profession.
    """
    departments = Department.objects.all()
    graduation_years = UserProfile.objects.filter(
        role='alumni',
        approval_status='approved',
        graduation_year__isnull=False
    ).values_list('graduation_year', flat=True).distinct().order_by('-graduation_year')

    # Initial query
    alumni_list = UserProfile.objects.filter(role='alumni', approval_status='approved').select_related('user', 'department')

    current_profile = get_user_profile(request.user)
    student_requests = {}
    if current_profile and current_profile.role == 'student':
        # Map alumni_id to status ('pending', 'accepted', 'rejected')
        # In case multiple requests exist historically, prioritize 'accepted' then 'pending'
        reqs = MentorshipRequest.objects.filter(student=current_profile).order_by('created_at')
        for r in reqs:
            student_requests[r.alumni_id] = r.status

    # Attach mentorship_status to each alumni object for convenient template access
    for al in alumni_list:
        al.mentorship_status = student_requests.get(al.id, None)

    return render(request, 'community/alumni_directory.html', {
        'departments': departments,
        'graduation_years': graduation_years,
        'alumni_list': alumni_list,
        'student_requests': student_requests,
    })

@require_approved_member
def directory_search_api(request):
    """
    Fetch API asynchronous endpoint for alumni directory search.
    Returns JSON list of matching alumni cards to dynamically render via JS.
    """
    name_query = request.GET.get('name', '').strip()
    department_id = request.GET.get('department', '').strip()
    year_query = request.GET.get('year', '').strip()
    profession_query = request.GET.get('profession', '').strip()

    qs = UserProfile.objects.filter(role='alumni', approval_status='approved').select_related('user', 'department')

    if name_query:
        qs = qs.filter(
            Q(user__first_name__icontains=name_query) |
            Q(user__last_name__icontains=name_query) |
            Q(user__username__icontains=name_query)
        )
    if department_id:
        qs = qs.filter(department_id=department_id)
    if year_query:
        try:
            qs = qs.filter(graduation_year=int(year_query))
        except ValueError:
            pass
    if profession_query:
        qs = qs.filter(
            Q(current_job__icontains=profession_query) |
            Q(company__icontains=profession_query) |
            Q(skills__icontains=profession_query)
        )

    results = []
    current_profile = get_user_profile(request.user)
    is_student = (current_profile.role == 'student') if current_profile else False

    student_requests = {}
    if is_student and current_profile:
        reqs = MentorshipRequest.objects.filter(student=current_profile).order_by('created_at')
        for r in reqs:
            student_requests[r.alumni_id] = r.status

    for al in qs:
        results.append({
            'id': al.id,
            'name': al.user.get_full_name() or al.user.username,
            'email': al.user.email,
            'department': al.department.name if al.department else 'N/A',
            'graduation_year': al.graduation_year or 'N/A',
            'current_job': al.current_job or 'Professional',
            'company': al.company or 'N/A',
            'experience': al.experience or '',
            'skills': al.skills or '',
            'interests': al.interests or '',
            'photo_url': al.photo.url if al.photo else '',
            'can_request_mentorship': is_student,
            'mentorship_status': student_requests.get(al.id, None),
        })

    return JsonResponse({'status': 'success', 'count': len(results), 'alumni': results})

# ==============================================================================
# MENTORSHIP WORKFLOW
# ==============================================================================

@require_approved_member
def request_mentorship_view(request, alumni_id):
    """Allows an approved student to send a mentorship request to an alumnus."""
    student_profile = get_user_profile(request.user)
    if student_profile.role != 'student' and not request.user.is_superuser:
        messages.error(request, "Only students can request mentorship.")
        return redirect('alumni_directory')

    alumni_profile = get_object_or_404(UserProfile, id=alumni_id, role='alumni', approval_status='approved')

    # Check if there is already an accepted or pending request
    existing_accepted = MentorshipRequest.objects.filter(
        student=student_profile,
        alumni=alumni_profile,
        status='accepted'
    ).first()
    if existing_accepted:
        messages.info(request, f"You already have an active/accepted mentorship connection with {alumni_profile.user.get_full_name() or alumni_profile.user.username}.")
        return redirect('student_dashboard')

    if request.method == 'POST':
        notes = request.POST.get('notes', '').strip()
        resume = request.FILES.get('resume')

        if resume and not resume.name.lower().endswith('.pdf'):
            messages.error(request, "Invalid file format. Please upload your resume as a PDF (.pdf) file.")
            return render(request, 'community/request_mentorship.html', {
                'alumni': alumni_profile,
                'student': student_profile,
            })

        # Prevent duplicate pending requests
        existing = MentorshipRequest.objects.filter(
            student=student_profile,
            alumni=alumni_profile,
            status='pending'
        ).first()

        if existing:
            messages.warning(request, f"You already have a pending mentorship request with {alumni_profile.user.get_full_name() or alumni_profile.user.username}.")
        else:
            MentorshipRequest.objects.create(
                student=student_profile,
                alumni=alumni_profile,
                notes=notes,
                resume=resume,
                status='pending'
            )
            create_notification(
                alumni_profile,
                f"New mentorship request from student {student_profile.user.get_full_name() or student_profile.user.username}.",
                "/dashboard/alumni/"
            )
            messages.success(request, f"Mentorship request sent to {alumni_profile.user.get_full_name() or alumni_profile.user.username}!")

        return redirect('student_dashboard')

    return render(request, 'community/request_mentorship.html', {
        'alumni': alumni_profile,
        'student': student_profile,
    })

@require_approved_member
def respond_mentorship_view(request, request_id, action):
    """
    Allows an alumnus to Accept (with optional contact details / guidance note) or Reject a student mentorship request.
    """
    alumni_profile = get_user_profile(request.user)
    req = get_object_or_404(MentorshipRequest, id=request_id)

    if req.alumni != alumni_profile and not request.user.is_superuser:
        return HttpResponseForbidden("You are not authorized to respond to this request.")

    if action == 'accepted':
        # Accept action can come via GET or POST with contact info
        contact_info = request.POST.get('contact_info', '').strip() if request.method == 'POST' else ''
        if not contact_info:
            # Fallback to alumni's email if not explicitly provided
            contact_info = f"Email: {alumni_profile.user.email}"
            if alumni_profile.current_job and alumni_profile.company:
                contact_info += f" ({alumni_profile.current_job} @ {alumni_profile.company})"

        req.status = 'accepted'
        req.contact_info = contact_info
        req.save()
        create_notification(
            req.student,
            f"Great news! {alumni_profile.user.get_full_name() or alumni_profile.user.username} accepted your mentorship request and shared contact info.",
            "/dashboard/student/"
        )
        messages.success(request, f"Mentorship request accepted and your contact information has been shared with {req.student.user.get_full_name() or req.student.user.username}.")

    elif action == 'rejected':
        req.status = 'rejected'
        req.save()
        create_notification(
            req.student,
            f"Your mentorship request to {alumni_profile.user.get_full_name() or alumni_profile.user.username} was not accepted at this time.",
            "/dashboard/student/"
        )
        messages.info(request, "Mentorship request declined.")
    else:
        messages.error(request, "Invalid action.")

    return redirect('alumni_dashboard')

# ==============================================================================
# CAREER OPPORTUNITIES
# ==============================================================================

@require_approved_member
def career_opportunities_view(request):
    """Approved jobs & internships visible only to approved logged-in students and alumni."""
    posts = CareerOpportunity.objects.filter(status='approved')
    return render(request, 'community/career_opportunities.html', {
        'opportunities': posts,
    })

@require_approved_member
def submit_career_view(request):
    """Allows approved alumni to submit job/internship posts (starts as pending)."""
    profile = get_user_profile(request.user)
    if profile.role != 'alumni' and not request.user.is_superuser:
        messages.error(request, "Only alumni can submit career opportunities.")
        return redirect('career_opportunities')

    if request.method == 'POST':
        form = CareerOpportunityForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.posted_by = profile
            post.status = 'pending'
            post.save()

            # Notify admins
            for adm in UserProfile.objects.filter(role='admin'):
                create_notification(adm, f"New career post '{post.title}' by {profile.user.username} awaiting review.", "/dashboard/admin/")

            messages.success(request, "Career opportunity submitted! It will appear once approved by an administrator.")
            return redirect('alumni_dashboard')
    else:
        form = CareerOpportunityForm()

    return render(request, 'community/submit_career.html', {'form': form})

@require_admin
def admin_career_management_view(request):
    """Admin page to view and moderate all alumni career opportunities."""
    pending_careers = CareerOpportunity.objects.filter(status='pending').select_related('posted_by__user')
    approved_careers = CareerOpportunity.objects.filter(status='approved').select_related('posted_by__user')
    rejected_careers = CareerOpportunity.objects.filter(status='rejected').select_related('posted_by__user')

    return render(request, 'community/admin_careers.html', {
        'pending_careers': pending_careers,
        'approved_careers': approved_careers,
        'rejected_careers': rejected_careers,
    })

@require_admin
def manage_career_view(request, career_id, action):
    """Admin approves, rejects, or removes a career post."""
    post = get_object_or_404(CareerOpportunity, id=career_id)
    if action == 'approve':
        post.status = 'approved'
        post.save()
        create_notification(post.posted_by, f"Your career post '{post.title}' has been approved and published!", "/careers/")
        messages.success(request, f"Opportunity '{post.title}' approved.")
    elif action == 'reject':
        post.status = 'rejected'
        post.save()
        create_notification(post.posted_by, f"Your career post '{post.title}' was reviewed and not approved.", "/dashboard/alumni/")
        messages.info(request, f"Opportunity '{post.title}' rejected.")
    elif action == 'delete':
        title = post.title
        post.delete()
        messages.success(request, f"Opportunity '{title}' deleted.")

    return redirect('admin_dashboard')

# ==============================================================================
# EVENTS & REGISTRATIONS
# ==============================================================================

@require_approved_member
def event_register_view(request, event_id):
    """One-click event registration for approved logged-in students/alumni."""
    event = get_object_or_404(Event, id=event_id)
    profile = get_user_profile(request.user)

    if event.is_full:
        messages.error(request, "Sorry, this event has reached maximum capacity.")
        return redirect('event_detail', event_id=event.id)

    registration, created = EventRegistration.objects.get_or_create(
        user_profile=profile,
        event=event
    )

    if created:
        create_notification(profile, f"You have successfully registered for {event.title}.", f"/events/{event.id}/")
        # Notify admins about the new event registration
        member_name = profile.user.get_full_name() or profile.user.username
        for adm in UserProfile.objects.filter(role='admin'):
            create_notification(
                adm,
                f"{member_name} ({profile.get_role_display()}) registered for '{event.title}'.",
                f"/events/{event.id}/"
            )
        messages.success(request, f"You are now registered for '{event.title}'!")
    else:
        messages.info(request, "You are already registered for this event.")

    return redirect('event_detail', event_id=event.id)

@require_approved_member
def event_cancel_view(request, event_id):
    """Cancel own event registration."""
    event = get_object_or_404(Event, id=event_id)
    profile = get_user_profile(request.user)
    deleted_count, _ = EventRegistration.objects.filter(user_profile=profile, event=event).delete()
    if deleted_count > 0:
        messages.info(request, f"Registration for '{event.title}' has been cancelled.")
    return redirect('dashboard_redirect')

@require_admin
def admin_event_create_view(request):
    """Admin creates a new event."""
    profile = get_user_profile(request.user)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = profile
            event.save()
            messages.success(request, f"Event '{event.title}' created successfully!")
            return redirect('events_public')
    else:
        form = EventForm()

    return render(request, 'community/admin_event_form.html', {'form': form, 'title': 'Create New Event'})

@require_admin
def admin_event_delete_view(request, event_id):
    """Admin deletes an event."""
    event = get_object_or_404(Event, id=event_id)
    event_title = event.title
    event.delete()
    messages.success(request, f"Event '{event_title}' deleted.")
    return redirect('events_public')

# ==============================================================================
# SUCCESS STORIES
# ==============================================================================

@require_approved_member
def submit_success_story_view(request):
    """Approved alumni submit success story, published directly without mandatory pre-approval."""
    profile = get_user_profile(request.user)
    if profile.role != 'alumni' and not request.user.is_superuser:
        messages.error(request, "Only alumni can submit success stories.")
        return redirect('success_stories_public')

    if request.method == 'POST':
        form = SuccessStoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.submitted_by = profile
            story.is_active = True  # Direct publication as per spec
            story.save()
            messages.success(request, "Your story has been published! Thank you for inspiring Westbridge students.")
            return redirect('success_stories_public')
    else:
        form = SuccessStoryForm()

    return render(request, 'community/submit_story.html', {'form': form})

@require_approved_member
def edit_success_story_view(request, story_id):
    """Allows alumni to edit only their own posted success story."""
    profile = get_user_profile(request.user)
    story = get_object_or_404(SuccessStory, id=story_id)

    # Permission check: Author or Superuser/Admin
    if story.submitted_by != profile and not (request.user.is_superuser or (profile and profile.role == 'admin')):
        return HttpResponseForbidden("You can only edit stories that you authored.")

    if request.method == 'POST':
        form = SuccessStoryForm(request.POST, request.FILES, instance=story)
        if form.is_valid():
            form.save()
            messages.success(request, f"Your story '{story.title}' has been updated successfully!")
            return redirect('success_stories_public')
    else:
        form = SuccessStoryForm(instance=story)

    return render(request, 'community/edit_story.html', {
        'form': form,
        'story': story,
    })

@require_approved_member
def delete_success_story_view(request, story_id):
    """Allows alumni to delete only their own posted success story."""
    profile = get_user_profile(request.user)
    story = get_object_or_404(SuccessStory, id=story_id)

    # Permission check: Author or Superuser/Admin
    if story.submitted_by != profile and not (request.user.is_superuser or (profile and profile.role == 'admin')):
        return HttpResponseForbidden("You can only delete stories that you authored.")

    story_title = story.title
    story.delete()
    messages.success(request, f"Your story '{story_title}' has been deleted.")
    
    # Return to previous page or dashboard
    if profile and profile.role == 'alumni':
        return redirect('alumni_dashboard')
    return redirect('success_stories_public')

@require_admin
def admin_delete_story_view(request, story_id):
    """Admin moderation: remove inappropriate or irrelevant stories."""
    story = get_object_or_404(SuccessStory, id=story_id)
    story_title = story.title
    story.delete()
    messages.success(request, f"Story '{story_title}' removed.")
    return redirect('success_stories_public')

# ==============================================================================
# ADMIN MANAGEMENT (USERS, DEPARTMENTS, MENTORSHIP)
# ==============================================================================

@require_admin
def admin_user_management_view(request):
    """Admin user management page to view and approve/reject student/alumni registrations."""
    pending_profiles = UserProfile.objects.filter(approval_status='pending').select_related('user', 'department')
    approved_profiles = UserProfile.objects.filter(approval_status='approved').select_related('user', 'department')
    rejected_profiles = UserProfile.objects.filter(approval_status='rejected').select_related('user', 'department')

    return render(request, 'community/admin_user_management.html', {
        'pending_profiles': pending_profiles,
        'approved_profiles': approved_profiles,
        'rejected_profiles': rejected_profiles,
    })

@require_admin
def admin_user_action_view(request, profile_id, action):
    """Approve or reject a user profile."""
    profile = get_object_or_404(UserProfile, id=profile_id)
    if action == 'approve':
        profile.approval_status = 'approved'
        profile.save()
        create_notification(profile, "Congratulations! Your Westbridge College Alumni Connect account has been approved.", "/dashboard/")
        messages.success(request, f"User {profile.user.username} approved.")
    elif action == 'reject':
        profile.approval_status = 'rejected'
        profile.save()
        create_notification(profile, "Your registration request was not approved by the administrator.", "")
        messages.info(request, f"User {profile.user.username} marked as rejected.")
    elif action == 'delete':
        username = profile.user.username
        profile.user.delete()
        messages.success(request, f"User {username} deleted permanently.")

    return redirect('admin_user_management')

@require_admin
def admin_department_management_view(request):
    """Admin adds, views and manages college departments."""
    # Count only approved enrolled profiles for each department
    departments = Department.objects.annotate(
        profile_count=Count('profiles', filter=Q(profiles__approval_status='approved'))
    )
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            dept = form.save()
            messages.success(request, f"Department '{dept.name}' added successfully.")
            return redirect('admin_department_management')
    else:
        form = DepartmentForm()

    return render(request, 'community/admin_departments.html', {
        'departments': departments,
        'form': form,
    })

@require_admin
def admin_department_delete_view(request, dept_id):
    """Admin removes a department."""
    dept = get_object_or_404(Department, id=dept_id)
    name = dept.name
    dept.delete()
    messages.success(request, f"Department '{name}' deleted.")
    return redirect('admin_department_management')

@require_admin
def admin_mentorship_monitoring_view(request):
    """Admin monitors all mentorship requests and can view reported issues."""
    requests = MentorshipRequest.objects.all().select_related('student__user', 'alumni__user')
    return render(request, 'community/admin_mentorship.html', {
        'mentorship_requests': requests,
    })

# ==============================================================================
# NOTIFICATIONS
# ==============================================================================

@require_approved_member
def mark_notification_read_view(request, notification_id):
    """Marks a single notification as read."""
    profile = get_user_profile(request.user)
    notif = get_object_or_404(Notification, id=notification_id, recipient=profile)
    notif.is_read = True
    notif.save()
    if notif.link:
        return redirect(notif.link)
    return redirect('dashboard_redirect')

@require_approved_member
def mark_all_notifications_read_view(request):
    """Marks all notifications for current profile as read."""
    profile = get_user_profile(request.user)
    Notification.objects.filter(recipient=profile, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('dashboard_redirect')
