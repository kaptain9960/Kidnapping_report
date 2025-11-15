from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth.views import PasswordChangeView
from apps.accounts.models import UserProfile
from .forms import UserRegistrationForm

def home(request):
    """Home page / landing page."""
    return render(request, 'accounts/home.html')

def about(request):
    """About page."""
    return render(request, 'accounts/about.html')

def contact(request):
    """Contact page."""
    return render(request, 'accounts/contact.html')

# def register(request):
    """User registration page."""
    if request.user.is_authenticated:
        return redirect('accounts:home')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to the Kidnapping Report System.")
            return redirect('accounts:home')
        # If form is invalid, it will fall through and render with errors
    else:
        # Create empty form for GET requests
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful! Welcome to the Kidnapping Report System.")
            return redirect('accounts:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    """User login page."""
    if request.user.is_authenticated:
        return redirect('accounts:home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('accounts:home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    """User logout."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('accounts:home')


@login_required
def profile(request):
    user = request.user
    profile = request.user

    assigned_cases = user.assigned_cases.all()
    active_cases = user.assigned_cases.exclude(status__in=['resolved', 'closed'])
    investigations = user.lead_investigations.all()

    context = {
        'user': user,
        'profile': profile,
        'assigned_cases': assigned_cases,
        'active_cases': active_cases,
        'investigations': investigations,
    }
    return render(request, 'accounts/profile.html', context)

def password_reset(request):
    return render(request, 'accounts/password-reset.html')


@login_required
def password_change(request):
    """Handle password change for authenticated users."""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Your password has been changed successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form,
        'page_title': 'Change Password'
    }
    return render(request, 'accounts/password_change.html', context)


def dashboard(request):
    return render(request, 'accounts/dashboard.html') 


@login_required
def edit_profile(request):
    """Handle profile editing for authenticated users."""
    user = request.user
    profile = user  # user IS the UserProfile
    
    if request.method == 'POST':
        # Update user fields
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        # Update profile fields
        if hasattr(profile, 'bio'):
            profile.bio = request.POST.get('bio', profile.bio)
        if 'profile_photo' in request.FILES:
            profile.profile_photo = request.FILES['profile_photo']
        profile.save()
        
        messages.success(request, "Your profile has been updated successfully!")
        return redirect('accounts:profile')
    
    context = {
        'user': user,
        'profile': profile,
        'page_title': 'Edit Profile'
    }
    return render(request, 'accounts/edit_profile.html', context)