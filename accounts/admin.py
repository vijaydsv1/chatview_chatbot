from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import UserProfile


admin.site.unregister(User)


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ('bio', 'avatar', 'phone')
    readonly_fields = ('avatar_preview',)
    
    def avatar_preview(self, obj):
        if obj.avatar:
            return mark_safe(f'<img src="{obj.avatar.url}" width="100" height="100" style="border-radius: 50%;" />')
        return "No avatar"
    avatar_preview.short_description = "Avatar Preview"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'full_name', 'is_staff', 'is_active', 'profile_status', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    list_per_page = 25
    actions = ['activate_users', 'deactivate_users', 'make_staff']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    readonly_fields = ('date_joined', 'last_login')
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}" if obj.first_name or obj.last_name else "-"
    full_name.short_description = 'Full Name'
    
    def profile_status(self, obj):
        try:
            profile = obj.userprofile
            return mark_safe('<span style="color: green;">✓ Complete</span>')
        except UserProfile.DoesNotExist:
            return mark_safe('<span style="color: red;">✗ Missing</span>')
    profile_status.short_description = 'Profile'
    

    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
    activate_users.short_description = "Activate selected users"
    
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_users.short_description = "Deactivate selected users"
    
    def make_staff(self, request, queryset):
        queryset.update(is_staff=True)
    make_staff.short_description = "Make selected users staff"


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'avatar_thumbnail', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email', 'phone')
    raw_id_fields = ('user',)
    readonly_fields = ('created_at', 'avatar_preview')
    fields = ('user', 'bio', 'avatar', 'avatar_preview', 'phone', 'created_at')
    
    def avatar_thumbnail(self, obj):
        if obj.avatar:
            return mark_safe(f'<img src="{obj.avatar.url}" width="40" height="40" style="border-radius: 50%;" />')
        return "No avatar"
    avatar_thumbnail.short_description = "Avatar"
    
    def avatar_preview(self, obj):
        if obj.avatar:
            return mark_safe(f'<img src="{obj.avatar.url}" width="150" height="150" style="border-radius: 10px;" />')
        return "No avatar uploaded"
    avatar_preview.short_description = "Avatar Preview"


admin.site.site_header = "ChatView Admin"
admin.site.site_title = "ChatView Admin Portal"
admin.site.index_title = "Welcome to ChatView Administration"