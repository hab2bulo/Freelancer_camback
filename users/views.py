"""
=================================================================
                    users/views.py
          Barcha user funksiyalari (forms siz)
=================================================================
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import User, Profile, Skill, Portfolio, Notification


def register_view(request):
    """
    Ro'yxatdan o'tish sahifasi
    
    GET: Forma ko'rsatish
    POST: Yangi user yaratish
    """
    if request.method == 'POST':
        # Ma'lumotlarni olish
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        role = request.POST.get('role', 'client')
        
        # Validation
        if not all([username, email, phone, password, password2]):
            messages.error(request, 'Barcha maydonlarni to\'ldiring!')
            return render(request, 'users/register.html')
        
        if password != password2:
            messages.error(request, 'Parollar bir xil emas!')
            return render(request, 'users/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Bu username band!')
            return render(request, 'users/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Bu email allaqachon ro\'yxatdan o\'tgan!')
            return render(request, 'users/register.html')
        
        if User.objects.filter(phone=phone).exists():
            messages.error(request, 'Bu telefon raqam band!')
            return render(request, 'users/register.html')
        
        # User yaratish
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        user.phone = phone
        user.role = role
        user.save()
        
        messages.success(request, 'Ro\'yxatdan muvaffaqiyatli o\'tdingiz! Login qiling.')
        return redirect('users:login')
    
    return render(request, 'users/register.html')


def login_view(request):
    """
    Login sahifasi
    
    GET: Forma ko'rsatish
    POST: Tizimga kirish
    """
    if request.user.is_authenticated:
        return redirect('users:profile', username=request.user.username)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Username va parol kiriting!')
            return render(request, 'users/login.html')
        
        # Authenticate
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {user.username}!')
            
            # Redirect to next or profile
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('users:profile', username=user.username)
        else:
            messages.error(request, 'Username yoki parol xato!')
    
    return render(request, 'users/login.html')


@login_required
def logout_view(request):
    """
    Logout - tizimdan chiqish
    """
    logout(request)
    messages.success(request, 'Tizimdan chiqdingiz!')
    return redirect('users:login')


def profile_view(request, username):
    """
    Profil sahifasi (public)
    
    Args:
        username: Ko'riladigan user username'i
    """
    user = get_object_or_404(User, username=username)
    profile = user.profile
    skills = user.skills.all()
    portfolios = user.portfolios.all()
    
    # Agar freelancer bo'lsa - productlarini ko'rsatamiz
    products = None
    if user.is_freelancer:
        products = user.products.filter(is_active=True)[:6]
    
    context = {
        'profile_user': user,
        'profile': profile,
        'skills': skills,
        'portfolios': portfolios,
        'products': products,
    }
    
    return render(request, 'users/profile.html', context)


@login_required
def profile_edit_view(request):
    """
    Profilni tahrirlash (faqat o'z profilini)
    """
    profile = request.user.profile
    
    if request.method == 'POST':
        # User ma'lumotlari
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        city = request.POST.get('city', '')
        region = request.POST.get('region', '')
        address = request.POST.get('address', '')
        
        # Profile ma'lumotlari
        bio = request.POST.get('bio', '')
        title = request.POST.get('title', '')
        experience_years = request.POST.get('experience_years', 0)
        hourly_rate = request.POST.get('hourly_rate', 0)
        portfolio_link = request.POST.get('portfolio_link', '')
        
        # Social
        telegram = request.POST.get('telegram', '')
        instagram = request.POST.get('instagram', '')
        facebook = request.POST.get('facebook', '')
        linkedin = request.POST.get('linkedin', '')
        website = request.POST.get('website', '')
        
        # User yangilash
        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.email = email
        request.user.phone = phone
        request.user.city = city
        request.user.region = region
        request.user.address = address
        request.user.save()
        
        # Profile yangilash
        profile.bio = bio
        profile.title = title
        profile.experience_years = int(experience_years) if experience_years else 0
        profile.hourly_rate = float(hourly_rate) if hourly_rate else 0
        profile.portfolio_link = portfolio_link
        profile.telegram = telegram
        profile.instagram = instagram
        profile.facebook = facebook
        profile.linkedin = linkedin
        profile.website = website
        
        # Rasm yuklash
        if request.FILES.get('avatar'):
            profile.avatar = request.FILES['avatar']
        if request.FILES.get('cover_image'):
            profile.cover_image = request.FILES['cover_image']
        
        profile.save()
        
        messages.success(request, 'Profil muvaffaqiyatli yangilandi!')
        return redirect('users:profile', username=request.user.username)
    
    context = {
        'profile': profile,
    }
    return render(request, 'users/profile_edit.html', context)


@login_required
def settings_view(request):
    """
    Sozlamalar sahifasi
    """
    profile = request.user.profile
    
    if request.method == 'POST':
        # Sozlamalarni yangilash
        profile.receive_notifications = request.POST.get('receive_notifications') == 'on'
        profile.receive_emails = request.POST.get('receive_emails') == 'on'
        profile.show_phone = request.POST.get('show_phone') == 'on'
        profile.show_email = request.POST.get('show_email') == 'on'
        profile.save()
        
        messages.success(request, 'Sozlamalar saqlandi!')
        return redirect('users:settings')
    
    context = {
        'profile': profile,
    }
    return render(request, 'users/settings.html', context)


@login_required
def notifications_view(request):
    """
    Bildirishnomalar sahifasi
    """
    notifications = request.user.notifications.all()[:50]
    
    # Barchasini o'qilgan qilish
    if request.GET.get('mark_all_read'):
        notifications.update(is_read=True)
        messages.success(request, 'Barcha bildirishnomalar o\'qilgan!')
        return redirect('users:notifications')
    
    context = {
        'notifications': notifications,
        'unread_count': request.user.notifications.filter(is_read=False).count(),
    }
    return render(request, 'users/notifications.html', context)


@login_required
def notification_read(request, notification_id):
    """
    Bitta notificationni o'qilgan qilish
    """
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    
    # Linkka yo'naltirish
    if notification.link:
        return redirect(notification.link)
    return redirect('users:notifications')


def freelancers_list_view(request):
    """
    Barcha freelancerlar ro'yxati
    """
    # Filter
    search = request.GET.get('search', '')
    category = request.GET.get('category', '')
    
    freelancers = User.objects.filter(role__in=['freelancer', 'both'])
    
    if search:
        freelancers = freelancers.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(profile__bio__icontains=search) |
            Q(profile__title__icontains=search)
        )
    
    context = {
        'freelancers': freelancers,
        'search': search,
    }
    return render(request, 'users/freelancers_list.html', context)


@login_required
def add_skill_view(request):
    """
    Ko'nikma qo'shish
    """
    if request.method == 'POST':
        name = request.POST.get('name')
        level = request.POST.get('level', 'beginner')
        years_experience = request.POST.get('years_experience', 0)
        
        if name:
            Skill.objects.create(
                user=request.user,
                name=name,
                level=level,
                years_experience=int(years_experience) if years_experience else 0
            )
            messages.success(request, 'Ko\'nikma qo\'shildi!')
        else:
            messages.error(request, 'Ko\'nikma nomini kiriting!')
        
        return redirect('users:profile', username=request.user.username)
    
    return redirect('users:profile', username=request.user.username)


@login_required
def delete_skill_view(request, skill_id):
    """
    Ko'nikmani o'chirish
    """
    skill = get_object_or_404(Skill, id=skill_id, user=request.user)
    skill.delete()
    messages.success(request, 'Ko\'nikma o\'chirildi!')
    return redirect('users:profile', username=request.user.username)


@login_required
def add_portfolio_view(request):
    """
    Portfolio qo'shish
    """
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        project_url = request.POST.get('project_url', '')
        tags = request.POST.get('tags', '')
        image = request.FILES.get('image')
        
        if title and description and image:
            Portfolio.objects.create(
                user=request.user,
                title=title,
                description=description,
                project_url=project_url,
                tags=tags,
                image=image
            )
            messages.success(request, 'Portfolio qo\'shildi!')
        else:
            messages.error(request, 'Barcha maydonlarni to\'ldiring!')
        
        return redirect('users:profile', username=request.user.username)
    
    return render(request, 'users/add_portfolio.html')


@login_required
def delete_portfolio_view(request, portfolio_id):
    """
    Portfolioni o'chirish
    """
    portfolio = get_object_or_404(Portfolio, id=portfolio_id, user=request.user)
    portfolio.delete()
    messages.success(request, 'Portfolio o\'chirildi!')
    return redirect('users:profile', username=request.user.username)