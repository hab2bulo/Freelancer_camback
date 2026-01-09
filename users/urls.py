"""
=================================================================
                    users/urls.py
          Barcha user URL marshrutlari
=================================================================
"""

from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Profile
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile-edit/', views.profile_edit_view, name='profile_edit'),
    path('settings/', views.settings_view, name='settings'),
    
    # Notifications
    path('notifications/', views.notifications_view, name='notifications'),
    path('notification/<int:notification_id>/', views.notification_read, name='notification_read'),
    
    # Freelancers
    path('freelancers/', views.freelancers_list_view, name='freelancers_list'),
    
    # Skills
    path('add-skill/', views.add_skill_view, name='add_skill'),
    path('delete-skill/<int:skill_id>/', views.delete_skill_view, name='delete_skill'),
    
    # Portfolio
    path('add-portfolio/', views.add_portfolio_view, name='add_portfolio'),
    path('delete-portfolio/<int:portfolio_id>/', views.delete_portfolio_view, name='delete_portfolio'),
]