"""
=================================================================
                    users/admin.py
          Admin panelda modellarni ko'rsatish
=================================================================
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile, Skill, Portfolio, Notification


class ProfileInline(admin.StackedInline):
    """
    User tahrirlashda Profile ham ko'rsatish
    """
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'


class SkillInline(admin.TabularInline):
    """
    User tahrirlashda Skill'lar ham ko'rsatish
    """
    model = Skill
    extra = 1
    verbose_name_plural = 'Skills'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom User Admin
    """
    # Ro'yxatda ko'rsatiladigan maydonlar
    list_display = ['username', 'email', 'phone', 'role', 'balance', 'is_verified', 'created_at']
    
    # Filter qilish uchun
    list_filter = ['role', 'is_verified', 'is_active', 'created_at']
    
    # Qidiruv
    search_fields = ['username', 'email', 'phone', 'first_name', 'last_name']
    
    # Inline'lar (User ichida boshqa modellar)
    inlines = [ProfileInline, SkillInline]
    
    # Tahrirlashda ko'rsatiladigan fieldsetlar
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('username', 'password', 'email', 'phone')
        }),
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('first_name', 'last_name', 'role')
        }),
        ('Manzil', {
            'fields': ('city', 'region', 'address')
        }),
        ('Tasdiqlash', {
            'fields': ('is_verified', 'is_phone_verified', 'is_email_verified')
        }),
        ('Moliyaviy', {
            'fields': ('balance', 'total_earned', 'total_spent')
        }),
        ('Statistika', {
            'fields': ('total_orders', 'is_active_now', 'last_seen')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    # Faqat o'qish uchun maydonlar
    readonly_fields = ['created_at', 'updated_at', 'last_seen']
    
    # Yangi user qo'shishda
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'phone', 'password1', 'password2', 'role'),
        }),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """
    Profile Admin
    """
    list_display = ['user', 'title', 'experience_years', 'hourly_rate', 'created_at']
    list_filter = ['experience_years', 'created_at']
    search_fields = ['user__username', 'user__email', 'title', 'bio']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Shaxsiy', {
            'fields': ('bio', 'avatar', 'cover_image')
        }),
        ('Freelancer', {
            'fields': ('title', 'portfolio_link', 'experience_years', 'hourly_rate')
        }),
        ('Ijtimoiy tarmoqlar', {
            'fields': ('telegram', 'instagram', 'facebook', 'linkedin', 'website')
        }),
        ('Sozlamalar', {
            'fields': ('receive_notifications', 'receive_emails', 'show_phone', 'show_email')
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    """
    Skill Admin
    """
    list_display = ['user', 'name', 'level', 'years_experience', 'created_at']
    list_filter = ['level', 'created_at']
    search_fields = ['user__username', 'name']


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    """
    Portfolio Admin
    """
    list_display = ['user', 'title', 'views', 'likes', 'is_featured', 'created_at']
    list_filter = ['is_featured', 'created_at']
    search_fields = ['user__username', 'title', 'description', 'tags']
    
    fieldsets = (
        ('Asosiy', {
            'fields': ('user', 'title', 'description', 'image', 'project_url')
        }),
        ('Qo\'shimcha', {
            'fields': ('tags', 'is_featured')
        }),
        ('Statistika', {
            'fields': ('views', 'likes')
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """
    Notification Admin
    """
    list_display = ['user', 'type', 'title', 'is_read', 'created_at']
    list_filter = ['type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'message']
    
    fieldsets = (
        ('Asosiy', {
            'fields': ('user', 'type', 'title', 'message')
        }),
        ('Havola', {
            'fields': ('link',)
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
    )
    
    readonly_fields = ['created_at']