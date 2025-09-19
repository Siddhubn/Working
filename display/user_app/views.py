from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomAuthenticationForm

def register_view(request):
    """
    Handles user registration.
    - If a user is already logged in, redirects them to the dashboard.
    - On successful registration (POST), it saves the new user, adds a success
      message, and redirects to the login page.
    - On failure, it displays error messages.
    """
    if request.user.is_authenticated:
        return redirect('output_app:dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            # Add a success message to be displayed on the next page
            messages.success(request, "Registration successful! Please sign in.")
            return redirect('user_app:login')
        else:
            # Display errors if the form is invalid
            for field in form.errors:
                for error in form.errors[field]:
                    messages.error(request, f"{form.fields[field].label}: {error}")
    else:
        form = CustomUserCreationForm()
        
    return render(request, 'user_app/register.html', {'form': form})

def login_view(request):
    """
    Handles user login.
    - If a user is already logged in, redirects them to the dashboard.
    - On successful login (POST), it authenticates the user, adds a success
      message, and redirects to the user's dashboard.
    - On failure, it displays an error message.
    """
    if request.user.is_authenticated:
        return redirect('output_app:dashboard')

    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                # Add a success message to be displayed on the dashboard
                messages.success(request, f"Welcome back, {username}!")
                return redirect('output_app:dashboard')
            else:
                messages.error(request, "Invalid username or password. Please try again.")
        else:
             messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = CustomAuthenticationForm()
        
    return render(request, 'user_app/login.html', {'form': form})

def logout_view(request):
    """
    Logs the current user out and redirects to the homepage with a message.
    """
    logout(request)
    messages.info(request, "You have been successfully logged out.")
    return redirect('logic_app:home')

