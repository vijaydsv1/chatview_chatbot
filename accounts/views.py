from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import login, logout
from django.contrib import messages
from .forms import SignUpForm, LoginForm, ProfileForm
from .models import UserProfile
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

class SignUpView(View):
    def get(self, request):
        return render(request, 'signup.html', {'form': SignUpForm()})

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully. Please login.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
        return render(request, 'signup.html', {'form': form})

class LoginView(View):
    def get(self, request):
        return render(request, 'login.html', {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            print(f"DEBUG: Logging in user: {user.username}")
            login(request, user)

            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            
            print(f"DEBUG: About to redirect to chat:home for user {user.username}")
            # messages.success(request, f'Welcome back {user.username}! You have been logged in successfully.')
            return redirect('chat:home')
        else:
            messages.error(request, 'Invalid username or password.')
        return render(request, 'login.html', {'form': form})

class LogoutView(View):
    def post(self, request):
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
        return redirect('login')

class DashboardView(LoginRequiredMixin, View):
    login_url = reverse_lazy('login')
    
    def get(self, request):
        return redirect('chat:home')

class ProfileView(LoginRequiredMixin, View):
    login_url = reverse_lazy('login')
    
    def get(self, request):
        try:
            profile = UserProfile.objects.select_related('user').get(user=request.user)
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
        form = ProfileForm(instance=profile, user=request.user)
        return render(request, 'profile.html', {'form': form})
    
    def post(self, request):
        try:
            profile = UserProfile.objects.select_related('user').get(user=request.user)
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
        
        form = ProfileForm(request.POST, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
        return render(request, 'profile.html', {'form': form})

