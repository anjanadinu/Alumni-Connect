from django import forms
from django.contrib.auth.models import User
from .models import Department, UserProfile, Event, CareerOpportunity, SuccessStory, MentorshipRequest

# ==============================================================================
# ALUMNI CONNECT - FORMS & VALIDATION
# ==============================================================================

class StudentRegistrationForm(forms.Form):
    """
    Separate registration form for Current Students.
    """
    full_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full name'})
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

    def clean_email(self):
        email = self.cleaned_data.get('email').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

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

    def clean_email(self):
        email = self.cleaned_data.get('email').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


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
    """
    class Meta:
        model = Event
        fields = ['title', 'event_date', 'event_time', 'venue', 'capacity', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Annual Alumni Meet 2026'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'event_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'venue': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. College Auditorium / Zoom Link'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Event highlights, schedule, and guest speakers...'}),
        }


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
