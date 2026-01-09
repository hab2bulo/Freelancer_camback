"""
=================================================================
                    orders/models.py
          Buyurtmalar va to'lovlar uchun barcha modellar
=================================================================
"""

from django.db import models
from django.utils import timezone
from users.models import User
from products.models import Product
import uuid


class Order(models.Model):
    """
    Order Model - Asosiy buyurtma modeli
    
    Bu model client va freelancer o'rtasidagi buyurtmani boshqaradi.
    
    Jarayon:
    1. Client product tanlaydi va buyurtma beradi (status: pending)
    2. Freelancer qabul qiladi (status: accepted)
    3. Ish boshlanadi (status: in_progress)
    4. Topshiriladi (status: delivered)
    5. Client tekshiradi va yakunlaydi (status: completed)
    
    Agar muammo bo'lsa:
    - Qayta ko'rib chiqish so'ralishi mumkin (status: revision)
    - Bekor qilinishi mumkin (status: cancelled)
    - Nizo ochilishi mumkin (status: disputed)
    """
    
    # ============ STATUS VARIANTLARI ============
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),          # Freelancer hali qabul qilmadi
        ('accepted', 'Qabul qilindi'),      # Freelancer qabul qildi
        ('in_progress', 'Jarayonda'),       # Ish boshlanmoqda/davom etmoqda
        ('revision', 'Qayta ko\'rib chiqish'),  # Client to'g'irlash so'radi
        ('delivered', 'Topshirildi'),       # Freelancer topshirdi, client tekshiryapti
        ('completed', 'Yakunlandi'),        # Hammasi tugadi, muvaffaqiyatli
        ('cancelled', 'Bekor qilindi'),     # Bekor qilindi
        ('disputed', 'Nizo'),               # Muammo bor, admin ko'rib chiqyapti
    ]
    
    # ============ TO'LOV STATUS VARIANTLARI ============
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),          # Hali to'lanmagan
        ('paid', 'To\'landi'),              # To'landi
        ('refunded', 'Qaytarildi'),         # Pul qaytarildi
        ('failed', 'Xatolik'),              # To'lovda xatolik
    ]
    
    # ============ BUYURTMA RAQAMI ============
    order_number = models.CharField(
        max_length=50, 
        unique=True, 
        editable=False,
        help_text="Avtomatik yaratiladi: ORD-ABC12345"
    )
    
    # ============ KIM VA NIMA ============
    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='client_orders',
        help_text="Kim buyurtma berdi (mijoz)"
    )
    freelancer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='freelancer_orders',
        help_text="Kim bajaradi (hunarmand)"
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='orders',
        help_text="Qaysi product buyurtma qilindi"
    )
    
    # ============ STATUSLAR ============
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Buyurtma holati"
    )
    payment_status = models.CharField(
        max_length=20, 
        choices=PAYMENT_STATUS_CHOICES, 
        default='pending',
        help_text="To'lov holati"
    )
    
    # ============ NARX (test to'lov uchun sodda) ============
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Product narxi (so'm)"
    )
    service_fee = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text="Platforma to'lovi (masalan 10%)"
    )
    total_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Jami summa (price + service_fee)"
    )
    
    # ============ CLIENT TALABLARI ============
    requirements = models.TextField(
        help_text="Client talablari va tafsilotlar. Nima qilish kerak?"
    )
    special_instructions = models.TextField(
        blank=True, 
        null=True,
        help_text="Maxsus ko'rsatmalar (ixtiyoriy)"
    )
    
    # ============ TOPSHIRISH ============
    delivery_days = models.IntegerField(
        default=7,
        help_text="Necha kunda topshirish kerak"
    )
    deadline = models.DateTimeField(
        help_text="Topshirish muddati (avtomatik hisoblanadi)"
    )
    delivered_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Qachon topshirildi"
    )
    
    # ============ QAYTA KO'RIB CHIQISH ============
    revision_count = models.IntegerField(
        default=0,
        help_text="Necha marta to'g'irlash so'ralgan"
    )
    max_revisions = models.IntegerField(
        default=2,
        help_text="Maksimal necha marta to'g'irlash mumkin"
    )
    
    # ============ BEKOR QILISH ============
    cancelled_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='cancelled_orders',
        help_text="Kim bekor qildi (client yoki freelancer)"
    )
    cancellation_reason = models.TextField(
        blank=True, 
        null=True,
        help_text="Nima uchun bekor qilindi"
    )
    
    # ============ REVIEW FLAGLARI ============
    is_rated_by_client = models.BooleanField(
        default=False,
        help_text="Client review yozdimi?"
    )
    is_rated_by_freelancer = models.BooleanField(
        default=False,
        help_text="Freelancer clientga review yozdimi?"
    )
    
    # ============ VAQTLAR ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Buyurtma yaratilgan vaqt"
    )
    accepted_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Freelancer qabul qilgan vaqt"
    )
    started_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Ish boshlangan vaqt"
    )
    completed_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Yakunlangan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi yangilangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
        # Database indexlar (tez qidirish)
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['client', '-created_at']),
            models.Index(fields=['freelancer', '-created_at']),
        ]
    
    def __str__(self):
        return f"Order #{self.order_number}"
    
    def save(self, *args, **kwargs):
        """
        Saqlashdan oldin ba'zi qiymatlarni avtomatik to'ldirish
        """
        # Order raqamini yaratish (agar yo'q bo'lsa)
        if not self.order_number:
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        
        # Deadline'ni hisoblash (agar yo'q bo'lsa)
        if not self.deadline and self.created_at:
            from datetime import timedelta
            self.deadline = self.created_at + timedelta(days=self.delivery_days)
        
        # Jami narxni hisoblash (agar yo'q bo'lsa)
        if self.price and not self.total_price:
            self.service_fee = self.price * 0.1  # 10% platform to'lovi
            self.total_price = self.price + self.service_fee
        
        super().save(*args, **kwargs)
    
    def can_request_revision(self):
        """
        Qayta ko'rib chiqish so'rash mumkinmi?
        
        Returns:
            bool: True agar mumkin bo'lsa
        """
        return self.revision_count < self.max_revisions and self.status == 'delivered'
    
    def is_overdue(self):
        """
        Deadline o'tib ketganmi?
        
        Returns:
            bool: True agar vaqt o'tgan bo'lsa
        """
        if self.deadline and self.status not in ['completed', 'cancelled', 'delivered']:
            return timezone.now() > self.deadline
        return False


class OrderFile(models.Model):
    """
    Order File Model - Buyurtma fayllari
    
    3 xil fayl turi:
    1. requirement: Client yuklaydigan fayllar (logo uchun sketch, text)
    2. delivery: Freelancer topshiradigan fayllar (tayyor logo, code)
    3. revision: Qayta ko'rib chiqish fayllari
    """
    
    # ============ FAYL TURLARI ============
    FILE_TYPE_CHOICES = [
        ('requirement', 'Talab fayli'),     # Client fayli
        ('delivery', 'Topshiriq'),          # Freelancer topshiriq fayli
        ('revision', 'Qayta ishlash'),      # Revision fayli
    ]
    
    # ============ ASOSIY BOG'LANISHLAR ============
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        related_name='files',
        help_text="Qaysi buyurtmaga tegishli"
    )
    uploaded_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        help_text="Kim yukladi"
    )
    
    # ============ FAYL MA'LUMOTLARI ============
    file = models.FileField(
        upload_to='orders/files/',
        help_text="Fayl (PDF, ZIP, JPG, PNG...)"
    )
    file_type = models.CharField(
        max_length=20, 
        choices=FILE_TYPE_CHOICES, 
        default='delivery',
        help_text="Fayl turi"
    )
    file_name = models.CharField(
        max_length=255,
        help_text="Fayl nomi"
    )
    file_size = models.IntegerField(
        help_text="Fayl hajmi (Bytes)"
    )
    
    # ============ TAVSIF ============
    description = models.TextField(
        blank=True, 
        null=True,
        help_text="Fayl haqida qisqacha"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yuklangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order.order_number} - {self.file_name}"


class Chat(models.Model):
    """
    Chat Model - Buyurtma bo'yicha chat xabarlari
    
    Client va freelancer o'rtasidagi muloqot.
    WebSocket uchun tayyor (real-time chat).
    
    4 xil xabar turi:
    1. text: Oddiy matn
    2. file: Fayl (PDF, DOCX...)
    3. image: Rasm
    4. system: Tizim xabari (Buyurtma qabul qilindi!)
    """
    
    # ============ XABAR TURLARI ============
    MESSAGE_TYPE_CHOICES = [
        ('text', 'Text'),           # Matn xabar
        ('file', 'File'),           # Fayl
        ('image', 'Image'),         # Rasm
        ('system', 'System'),       # Tizim xabari
    ]
    
    # ============ ASOSIY BOG'LANISHLAR ============
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        related_name='chats',
        help_text="Qaysi buyurtmaga oid chat"
    )
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sent_messages',
        help_text="Kim yubordi"
    )
    
    # ============ XABAR TURI VA MATNI ============
    message_type = models.CharField(
        max_length=20, 
        choices=MESSAGE_TYPE_CHOICES, 
        default='text',
        help_text="Xabar turi"
    )
    message = models.TextField(
        blank=True, 
        null=True,
        help_text="Xabar matni (text uchun)"
    )
    
    # ============ FAYLLAR ============
    file = models.FileField(
        upload_to='chats/files/', 
        blank=True, 
        null=True,
        help_text="Fayl (agar file xabar bo'lsa)"
    )
    image = models.ImageField(
        upload_to='chats/images/', 
        blank=True, 
        null=True,
        help_text="Rasm (agar image xabar bo'lsa)"
    )
    
    # ============ STATUS ============
    is_read = models.BooleanField(
        default=False,
        help_text="O'qilganmi?"
    )
    is_edited = models.BooleanField(
        default=False,
        help_text="Tahrirlanganmi?"
    )
    read_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Qachon o'qilgan"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yuborilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    class Meta:
        ordering = ['created_at']  # Eskidan yangisiga
        indexes = [
            models.Index(fields=['order', 'created_at']),
            models.Index(fields=['sender', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.sender.username} → Order #{self.order.order_number}"
    
    def mark_as_read(self):
        """
        Xabarni o'qilgan deb belgilash.
        
        Misol:
            message = Chat.objects.get(id=1)
            message.mark_as_read()
        """
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])


class Transaction(models.Model):
    """
    Transaction Model - To'lov tarixi
    
    Test rejimi uchun sodda variant (integer pul).
    Barcha to'lovlar va pul o'tkazmalari shu yerda saqlanadi.
    
    Transaction turlari:
    1. deposit: Hisobga pul qo'shish
    2. payment: Buyurtma uchun to'lov
    3. withdrawal: Pul yechish
    4. refund: Pul qaytarish
    5. commission: Platform komissiyasi
    6. earning: Daromad (freelancer topdi)
    """
    
    # ============ TRANSACTION TURLARI ============
    TRANSACTION_TYPE_CHOICES = [
        ('deposit', 'Hisobga qo\'shish'),       # Pul qo'shish
        ('payment', 'Buyurtma to\'lovi'),       # Buyurtma to'lovi
        ('withdrawal', 'Pul yechish'),          # Pul olish
        ('refund', 'Qaytarish'),                # Pul qaytarish
        ('commission', 'Komissiya'),            # Platform to'lovi
        ('earning', 'Daromad'),                 # Freelancer daromadi
    ]
    
    # ============ STATUS VARIANTLARI ============
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),      # Hali bajarilyapti
        ('completed', 'Bajarildi'),     # Muvaffaqiyatli
        ('failed', 'Xatolik'),          # Xatolik yuz berdi
        ('cancelled', 'Bekor qilindi'), # Bekor qilindi
    ]
    
    # ============ ASOSIY BOG'LANISHLAR ============
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='transactions',
        help_text="Kimning transactioni"
    )
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='transactions',
        help_text="Qaysi buyurtmaga oid (agar buyurtma bo'lsa)"
    )
    
    # ============ TRANSACTION MA'LUMOTLARI ============
    transaction_type = models.CharField(
        max_length=20, 
        choices=TRANSACTION_TYPE_CHOICES,
        help_text="Transaction turi"
    )
    amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Summa (so'm)"
    )
    
    # ============ STATUS ============
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Transaction holati"
    )
    
    # ============ BALANS (oldin va keyin) ============
    balance_before = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Transaction oldidagi balans"
    )
    balance_after = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Transaction keyingi balans"
    )
    
    # ============ TAVSIF ============
    description = models.TextField(
        blank=True, 
        null=True,
        help_text="Transaction haqida batafsil"
    )
    note = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Qisqacha eslatma"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Boshlangan vaqt"
    )
    completed_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Yakunlangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} - {self.amount} so'm"


class Dispute(models.Model):
    """
    Dispute Model - Nizo/Shikoyat
    
    Agar buyurtmada muammo bo'lsa, client yoki freelancer nizo ochishi mumkin.
    Admin ko'rib chiqadi va hal qiladi.
    
    Jarayon:
    1. Nizo ochiladi (status: open)
    2. Admin ko'rib chiqadi (status: investigating)
    3. Hal qilinadi (status: resolved)
    4. Yopiladi (status: closed)
    """
    
    # ============ STATUS VARIANTLARI ============
    STATUS_CHOICES = [
        ('open', 'Ochiq'),                      # Yangi ochilgan
        ('investigating', 'Ko\'rib chiqilmoqda'),  # Admin ko'rib chiqyapti
        ('resolved', 'Hal qilindi'),            # Hal qilindi
        ('closed', 'Yopildi'),                  # Yopildi
    ]
    
    # ============ ASOSIY BOG'LANISHLAR ============
    order = models.OneToOneField(
        Order, 
        on_delete=models.CASCADE, 
        related_name='dispute',
        help_text="Qaysi buyurtmaga oid (bir buyurtmaga bir nizo)"
    )
    opened_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='opened_disputes',
        help_text="Kim ochdi (client yoki freelancer)"
    )
    
    # ============ NIZO MA'LUMOTLARI ============
    reason = models.TextField(
        help_text="Nima uchun nizo ochildi? Muammo nima?"
    )
    evidence = models.TextField(
        blank=True, 
        null=True,
        help_text="Dalillar, screenshot, fayl linklari"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='open',
        help_text="Nizo holati"
    )
    
    # ============ ADMIN QARORI ============
    resolved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='resolved_disputes',
        help_text="Qaysi admin hal qildi"
    )
    resolution = models.TextField(
        blank=True, 
        null=True,
        help_text="Admin qarori va izoh"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Ochilgan vaqt"
    )
    resolved_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Hal qilingan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi yangilangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Dispute - Order #{self.order.order_number}"


class Milestone(models.Model):
    """
    Milestone Model - Buyurtma bosqichlari
    
    Katta loyihalar uchun - ishni bosqichlarga bo'lish.
    Har bir bosqich: ish, narx, muddat.
    
    Misol:
    Website yasash loyihasi:
    - Milestone 1: Dizayn (200,000 so'm, 5 kun)
    - Milestone 2: Frontend (300,000 so'm, 7 kun)
    - Milestone 3: Backend (400,000 so'm, 10 kun)
    - Milestone 4: Deploy (100,000 so'm, 2 kun)
    """
    
    # ============ STATUS VARIANTLARI ============
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),          # Hali boshlanmagan
        ('in_progress', 'Jarayonda'),       # Hozir qilyapti
        ('completed', 'Yakunlandi'),        # Bajarildi
        ('approved', 'Tasdiqlandi'),        # Client tasdiqladi
    ]
    
    # ============ ASOSIY BOG'LANISHLAR ============
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        related_name='milestones',
        help_text="Qaysi buyurtmaning bosqichi"
    )
    
    # ============ MILESTONE MA'LUMOTLARI ============
    title = models.CharField(
        max_length=255,
        help_text="Bosqich nomi (Dizayn, Frontend...)"
    )
    description = models.TextField(
        help_text="Bu bosqichda nima qilinadi"
    )
    
    # ============ NARX ============
    amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Bu bosqich narxi"
    )
    
    # ============ STATUS ============
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Bosqich holati"
    )
    
    # ============ TARTIB ============
    order_number = models.IntegerField(
        default=1,
        help_text="Tartib raqami (1, 2, 3...)"
    )
    
    # ============ MUDDAT ============
    due_date = models.DateTimeField(
        help_text="Qachongacha bajarish kerak"
    )
    completed_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Qachon bajarildi"
    )
    approved_at = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Qachon client tasdiqladi"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yaratilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi yangilangan vaqt"
    )
    
    class Meta:
        ordering = ['order_number', 'created_at']
        # Bir buyurtmada bir xil order_number bo'lmasligi kerak
        unique_together = ['order', 'order_number']
    
    def __str__(self):
        return f"{self.order.order_number} - {self.title}"