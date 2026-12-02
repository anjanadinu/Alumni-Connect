import re
from datetime import date
from django import forms
from django.contrib.auth.models import User
from .models import Department, UserProfile, Event, CareerOpportunity, SuccessStory, MentorshipRequest

# ==============================================================================
# ALUMNI CONNECT - FORMS & VALIDATION
# ==============================================================================

def validate_custom_username(username):
    username = username.strip()
    if not re.match(r'^[a-zA-Z0-9_.-]+$', username):
        raise forms.ValidationError(
            "Username can only contain letters, numbers, underscores (_), hyphens (-), and periods (.). Spaces and other special characters are invalid."
        )
    if len(username) < 3:
        raise forms.ValidationError("Username must be at least 3 characters long.")
    if User.objects.filter(username__iexact=username).exists():
        raise forms.ValidationError("This username is already taken. Please choose another.")
    return username

def validate_custom_email(email):
    email = email.strip().lower()
    # Check for valid standard email format with allowed characters only (no quotes, backslashes, spaces, angular brackets, commas)
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        raise forms.ValidationError(
            "Email contains invalid characters or an invalid format. Only alphanumeric characters, dots, underscores, hyphens, and standard domain format are allowed."
        )
    if User.objects.filter(email__iexact=email).exists():
        raise forms.ValidationError("An account with this email already exists.")
    return email

def validate_custom_password(password):
    # Length check
    if len(password) < 6:
        raise forms.ValidationError("Password must be at least 6 characters long.")
    # Check for disallowed characters such as spaces, quotes, control characters, or angle brackets
    disallowed_chars = [' ', '"', "'", '<', '>', '\\', '`']
    found_invalid = [c for c in disallowed_chars if c in password]
    if found_invalid:
        display_invalid = ' '.join(f"'{c}'" if c != ' ' else "'space'" for c in found_invalid)
        raise forms.ValidationError(
            f"Password contains invalid character(s): {display_invalid}. Spaces, quotes, backslashes, and angle brackets are not permitted."
        )
    # Password must contain at least one letter and at least one digit or special symbol (@, $, !, %, *, ?, &, #, _, -)
    if not re.search(r'[a-zA-Z]', password):
        raise forms.ValidationError("Password must contain at least one alphabet letter.")
    if not re.search(r'[0-9@$!%*?&#_.-]', password):
        raise forms.ValidationError("Password must contain at least one number or special character.")
    return password

class StudentRegistrationForm(forms.Form):
    """
    Separate registration form for Current Students.
    """
    full_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full name'})
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a unique username'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'})
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create a strong password'})
    )
    student_id = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. WB2023CS042'})
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=True,
        empty_label="Select Department",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    course = forms.CharField(
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. B.Tech Computer Science & Engineering'})
    )
    current_year = forms.ChoiceField(
        choices=[('', 'Select Current Year'), ('1st Year', '1st Year'), ('2nd Year', '2nd Year'), ('3rd Year', '3rd Year'), ('4th Year', '4th Year'), ('Postgraduate', 'Postgraduate')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    photo = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    def clean_username(self):
        return validate_custom_username(self.cleaned_data.get('username', ''))

    def clean_email(self):
        return validate_custom_email(self.cleaned_data.get('email', ''))

    def clean_password(self):
        return validate_custom_password(self.cleaned_data.get('password', ''))

    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id').strip()
        if UserProfile.objects.filter(student_id__iexact=student_id).exists():
            raise forms.ValidationError("This Student ID is already registered.")
        return student_id


class AlumniRegistrationForm(forms.Form):
    """
    Separate registration form for Alumni.
    """
    full_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full name'})
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a unique username'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'alumni@example.com'})
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create a strong password'})
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=True,
        empty_label="Select Department",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    course = forms.CharField(
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. B.Tech Information Technology'})
    )
    graduation_year = forms.IntegerField(
        required=True,
        min_value=1950,
        max_value=2100,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2022'})
    )
    current_job = forms.CharField(
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Software Engineer'})
    )
    company = forms.CharField(
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Microsoft / Freelance'})
    )
    experience = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief summary of your professional background'})
    )
    skills = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Python, Django, Cloud, UI/UX'})
    )
    interests = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Tech mentorship, Hackathons, AI'})
    )
    photo = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    def clean_username(self):
        return validate_custom_username(self.cleaned_data.get('username', ''))

    def clean_email(self):
        return validate_custom_email(self.cleaned_data.get('email', ''))

    def clean_password(self):
        return validate_custom_password(self.cleaned_data.get('password', ''))


class ProfileEditForm(forms.ModelForm):
    """
    Profile update form for Students and Alumni.
    User edits their own profile details without admin re-approval.
    """
    first_name = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = UserProfile
        fields = [
            'department', 'course', 'current_year', 'graduation_year',
            'current_job', 'company', 'experience', 'skills', 'interests', 'photo'
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-select'}),
            'course': forms.TextInput(attrs={'class': 'form-control'}),
            'current_year': forms.TextInput(attrs={'class': 'form-control'}),
            'graduation_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'current_job': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'experience': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'skills': forms.TextInput(attrs={'class': 'form-control'}),
            'interests': forms.TextInput(attrs={'class': 'form-control'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            if self.instance.role == 'student':
                self.fields.pop('graduation_year', None)
                self.fields.pop('current_job', None)
                self.fields.pop('company', None)
            elif self.instance.role == 'alumni':
                self.fields.pop('current_year', None)


class CareerOpportunityForm(forms.ModelForm):
    """
    Opportunity submission form for approved alumni.
    """
    class Meta:
        model = CareerOpportunity
        fields = ['opportunity_type', 'title', 'company', 'location', 'description', 'application_link']
        widgets = {
            'opportunity_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Graduate Software Engineer'}),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. TechCorp Solutions'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. London / Remote'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Responsibilities, requirements and perks...'}),
            'application_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://company.com/jobs/apply/123'}),
        }


class SuccessStoryForm(forms.ModelForm):
    """
    Success story submission form for approved alumni.
    """
    class Meta:
        model = SuccessStory
        fields = ['title', 'description', 'photo']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. From Westbridge Labs to Senior Architect'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Share your journey, memorable advice, and milestone achievements...'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }


class EventForm(forms.ModelForm):
    """
    Event creation and update form for administrators.
    Allows image upload and restricts date selection to today and future dates.
    """
    class Meta:
        model = Event
        fields = ['title', 'event_date', 'event_time', 'venue', 'capacity', 'image', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Annual Alumni Meet 2026'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'event_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'venue': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. College Auditorium / Seminar Hall'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Event highlights, schedule, and guest speakers...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Enforce HTML5 min date attribute to today's date so past dates are blocked in the picker
        today_str = date.today().strftime('%Y-%m-%d')
        self.fields['event_date'].widget.attrs['min'] = today_str

    def clean_event_date(self):
        selected_date = self.cleaned_data.get('event_date')
        if selected_date and selected_date < date.today():
            raise forms.ValidationError("Event date cannot be in the past. Please select today or an upcoming date.")
        return selected_date


class DepartmentForm(forms.ModelForm):
    """
    Department management form for administrators.
    """
    class Meta:
        model = Department
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Department of Computer Science'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief description of the department...'}),
        }
