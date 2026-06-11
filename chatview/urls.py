from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from accounts import views as account_views

def home(request):
    if request.user.is_authenticated:
        return redirect('chat:home')
    return redirect('login')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('chat/', include('chat.urls')),
    path('login/', account_views.LoginView.as_view(), name='login'),
    path('signup/', account_views.SignUpView.as_view(), name='signup'),
    path('logout/', account_views.LogoutView.as_view(), name='logout'),
    path('', home, name='home'),
]
