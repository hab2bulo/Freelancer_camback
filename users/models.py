"""
=================================================================
                    users/models.py
          Foydalanuvchilar uchun barcha modellar
=================================================================
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg


class User(AbstractUser):
    """
    Custom User Model
    
    Django'ning standart User modelini kengaytirish.
    Har bir user client, freelancer yoki ikkalasi ham bo'lishi mumkin.
    
    Asosiy maydonlar:
    - username, password, first_name, last_name (Django'dan)
    - role: client/freelancer/both
    - phone: telefon raqami (unique)
    - email: email (unique) 
    - balance: hisobdagi pul miqdori (test to'lov uchun)
    - is_verified: admin tasdiqlagan
    - total_orders: jami buyurtmalar
    - total_earned: jami topilgan pul (freelancer)
    - total_spent: jami sarflangan pul (client)
    """
    
    # User roli (client, freelancer yoki ikkalasi)
    ROLE_CHOICES = [
        ('client', 'Client'),           # Mijoz - xizmat buyurtma qiladi
        ('freelancer', 'Freelancer'),   # Hunarmand - xizmat ko'rsatadi
        ('both', 'Both'),               # Ikkalasi ham
    ]
    
    # ============ ASOSIY MA'LUMOTLAR ============
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='client',
        help_text="Foydalanuvchi turi: mijoz yoki hunarmand"
    )
    
    # ============ BOG'LANISH ============
    phone = models.CharField(
        max_length=20, 
        unique=True,
        help_text="Telefon raqami, takrorlanmasligi kerak"
    )
    email = models.EmailField(
        unique=True,
        help_text="Email manzil, takrorlanmasligi kerak"
    )
    
    # ============ MANZIL ============
    city = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Shahar (Toshkent, Samarqand...)"
    )
    region = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Viloyat yoki tuman"
    )
    address = models.TextField(
        blank=True, 
        null=True,
        help_text="To'liq ko'cha manzili"
    )
    
    # ============ TASDIQLASH ============
    is_verified = models.BooleanField(
        default=False,
        help_text="Admin tasdiqlagan (verified badge)"
    )
    is_phone_verified = models.BooleanField(
        default=False,
        help_text="Telefon SMS orqali tasdiqlangan"
    )
    is_email_verified = models.BooleanField(
        default=False,
        help_text="Email link orqali tasdiqlangan"
    )
    
    # ============ MOLIYAVIY (test uchun sodda variant) ============
    balance = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Hisobdagi pul (so'm). Test to'lov uchun integer sifatida"
    )
    
    # ============ STATISTIKA ============
    total_orders = models.IntegerField(
        default=0,
        help_text="Jami buyurtmalar soni (client va freelancer uchun)"
    )
    total_earned = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Freelancer topgan jami pul"
    )
    total_spent = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Client sarflagan jami pul"
    )
    
    # ============ ONLINE STATUS ============
    is_active_now = models.BooleanField(
        default=False,
        help_text="Hozir onlinemi? (WebSocket uchun)"
    )
    last_seen = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi online bo'lgan vaqt"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Ro'yxatdan o'tgan sana"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi o'zgartirilgan sana"
    )
    
    # ============ DJANGO AUTH FIX ============
    # CustomUser ishlatganda groups va permissions conflict bo'lishi mumkin
    # Shuning uchun related_name o'zgartiramiz
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    
    def __str__(self):
        """Admin panelda va shell'da ko'rinishi"""
        return f"{self.username} ({self.role})"
    
    @property
    def is_freelancer(self):
        """
        Bu user freelancer ekanligini tekshiradi
        
        Returns:
            bool: True agar freelancer yoki both bo'lsa
        """
        return self.role in ['freelancer', 'both']
    
    @property
    def is_client(self):
        """
        Bu user client ekanligini tekshiradi
        
        Returns:
            bool: True agar client yoki both bo'lsa
        """
        return self.role in ['client', 'both']
    
    def get_average_rating(self):
        """
        Freelancer uchun o'rtacha ratingni hisoblaydi
        Barcha productlaridagi reviewlarni o'rtachasini oladi
        
        Returns:
            float: 0.0 dan 5.0 gacha, agar review bo'lmasa 0
        """
        from products.models import Review
        avg = Review.objects.filter(
            product__freelancer=self
        ).aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0
    
    def get_total_reviews(self):
        """
        Freelancerga berilgan jami reviewlar sonini qaytaradi
        
        Returns:
            int: Reviewlar soni
        """
        from products.models import Review
        return Review.objects.filter(product__freelancer=self).count()
    
    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['-created_at']  # Eng yangilari birinchi


class Profile(models.Model):
    """
    Profile Model
    
    User modeliga qo'shimcha ma'lumotlar.
    Har bir User uchun 1 ta Profile yaratiladi (OneToOne).
    
    Ichida:
    - bio: haqida
    - avatar: profil rasmi  
    - cover_image: orqa fon
    - portfolio_link: portfolio website
    - experience_years: tajriba yillari
    - hourly_rate: soatlik narx
    - ijtimoiy tarmoq linklari
    - sozlamalar
    """
    
    # ============ USER BILAN BOG'LANISH ============
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        help_text="Qaysi userga tegishli (har user uchun 1 ta profile)"
    )
    
    # ============ SHAXSIY MA'LUMOTLAR ============
    bio = models.TextField(
        blank=True, 
        null=True, 
        max_length=1000,
        help_text="O'zingiz haqingizda (max 1000 belgi)"
    )
    avatar = models.ImageField(
        upload_to='avatars/', 
        blank=True, 
        null=True,
        help_text="Profil rasmi (users/avatars/ papkaga saqlanadi)"
    )
    cover_image = models.ImageField(
        upload_to='covers/', 
        blank=True, 
        null=True,
        help_text="Profil orqa fon rasmi"
    )
    
    # ============ FREELANCER MA'LUMOTLARI ============
    portfolio_link = models.URLField(
        blank=True, 
        null=True,
        help_text="Portfolio website (Behance, Dribbble, personal site)"
    )
    experience_years = models.IntegerField(
        default=0,
        help_text="Necha yillik tajriba"
    )
    hourly_rate = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Soatlik narx (so'm)"
    )
    title = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Kasb/lavozim (Web Developer, Logo Designer...)"
    )
    
    # ============ IJTIMOIY TARMOQLAR ============
    telegram = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Telegram username (@john_doe)"
    )
    instagram = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Instagram username"
    )
    facebook = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="Facebook profile URL"
    )
    linkedin = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        help_text="LinkedIn profile URL"
    )
    website = models.URLField(
        blank=True, 
        null=True,
        help_text="Shaxsiy website"
    )
    
    # ============ SOZLAMALAR ============
    receive_notifications = models.BooleanField(
        default=True,
        help_text="Bildirishnoma qabul qilish (True/False)"
    )
    receive_emails = models.BooleanField(
        default=True,
        help_text="Email xabarnoma olish (True/False)"
    )
    show_phone = models.BooleanField(
        default=False,
        help_text="Telefon raqamni barchaga ko'rsatish"
    )
    show_email = models.BooleanField(
        default=True,
        help_text="Emailni barchaga ko'rsatish"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Profile yaratilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    def __str__(self):
        return f"{self.user.username} Profile"
    
    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"


class Skill(models.Model):
    """
    Skill Model - Hunarmand ko'nikmalari
    
    Har bir freelancer o'z ko'nikmalarini qo'shadi.
    Har bir skill: nom, daraja, tajriba.
    
    Misol:
    - Python - Expert - 5 yil
    - Django - Advanced - 3 yil
    - Design - Beginner - 1 yil
    """
    
    # ============ DARAJA TANLOVLARI ============
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),           # Boshlang'ich
        ('intermediate', 'Intermediate'),   # O'rta
        ('advanced', 'Advanced'),           # Yuqori
        ('expert', 'Expert'),               # Mutaxassis
    ]
    
    # ============ ASOSIY MAYDONLAR ============
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='skills',
        help_text="Qaysi freelancerning ko'nikmasi"
    )
    name = models.CharField(
        max_length=100,
        help_text="Ko'nikma nomi (Python, Photoshop, Video Editing...)"
    )
    level = models.CharField(
        max_length=20, 
        choices=LEVEL_CHOICES, 
        default='beginner',
        help_text="Ko'nikma darajasi"
    )
    years_experience = models.IntegerField(
        default=0,
        help_text="Bu ko'nikmada necha yillik tajriba"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Qo'shilgan vaqt"
    )
    
    class Meta:
        # Bir user bir xil ko'nikmani ikki marta qo'sha olmasligi kerak
        unique_together = ['user', 'name']
        ordering = ['-level', 'name']  # Yuqori darajadagilari birinchi
        verbose_name = "Skill"
        verbose_name_plural = "Skills"
    
    def __str__(self):
        return f"{self.user.username} - {self.name} ({self.level})"


class Portfolio(models.Model):
    """
    Portfolio Model - Ish namunalari
    
    Freelancer o'z qilgan ishlarini namoyish qiladi.
    Har bir portfolio: rasm, tavsif, link, taglar.
    
    Misol:
    - E-commerce website - Company ABC uchun
    - Mobile app design - Startup XYZ uchun
    """
    
    # ============ ASOSIY MAYDONLAR ============
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='portfolios',
        help_text="Qaysi freelancerning ishi"
    )
    title = models.CharField(
        max_length=255,
        help_text="Loyiha nomi"
    )
    description = models.TextField(
        help_text="Loyiha haqida batafsil (nima qilganingiz, qanday qilganingiz)"
    )
    image = models.ImageField(
        upload_to='portfolios/',
        help_text="Loyiha screenshot yoki rasmi"
    )
    project_url = models.URLField(
        blank=True, 
        null=True,
        help_text="Agar loyiha online bo'lsa (website link)"
    )
    
    # ============ QIDIRUV UCHUN ============
    tags = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Taglar vergul bilan: Design, Web, Mobile, React"
    )
    
    # ============ STATISTIKA ============
    views = models.IntegerField(
        default=0,
        help_text="Necha marta ko'rilgan"
    )
    likes = models.IntegerField(
        default=0,
        help_text="Necha like olgan"
    )
    
    # ============ STATUS ============
    is_featured = models.BooleanField(
        default=False,
        help_text="Asosiy sahifada ko'rsatilsinmi?"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Qo'shilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
        verbose_name = "Portfolio"
        verbose_name_plural = "Portfolios"
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"


class Notification(models.Model):
    """
    Notification Model - Bildirishnomalar
    
    Foydalanuvchilarga turli xil bildirishnomalar yuborish.
    
    Notification turlari:
    - order: Yangi buyurtma, buyurtma holati o'zgardi
    - message: Yangi chat xabari
    - review: Sizga review yozildi
    - payment: To'lov amalga oshdi
    - system: Tizim xabarlari (yangilanish, texnik ishlar)
    """
    
    # ============ NOTIFICATION TURLARI ============
    TYPE_CHOICES = [
        ('order', 'Order'),         # Buyurtma
        ('message', 'Message'),     # Xabar
        ('review', 'Review'),       # Sharh
        ('payment', 'Payment'),     # To'lov
        ('system', 'System'),       # Tizim
    ]
    
    # ============ ASOSIY MAYDONLAR ============
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='notifications',
        help_text="Kimga bildirishnoma"
    )
    type = models.CharField(
        max_length=20, 
        choices=TYPE_CHOICES,
        help_text="Bildirishnoma turi"
    )
    title = models.CharField(
        max_length=255,
        help_text="Qisqa sarlavha (Yangi buyurtma!)"
    )
    message = models.TextField(
        help_text="To'liq xabar matni"
    )
    
    # ============ HAVOLALAR ============
    link = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Boradigan URL (/orders/123/, /messages/)"
    )
    
    # ============ STATUS ============
    is_read = models.BooleanField(
        default=False,
        help_text="O'qilganmi? False - yangi, True - o'qilgan"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yuborilgan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"