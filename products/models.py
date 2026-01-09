"""
=================================================================
                    products/models.py
          Mahsulotlar va xizmatlar uchun barcha modellar
=================================================================
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg
from django.utils.text import slugify
from users.models import User


class Category(models.Model):
    """
    Category Model - Xizmat kategoriyalari
    
    Hierarchik kategoriya tizimi (ota-bola).
    Bir kategoriya ichida boshqa kategoriyalar bo'lishi mumkin.
    
    Misol:
    - Dizayn (ota)
        - Logo Dizayn (bola)
        - Web Dizayn (bola)
        - Mobil Dizayn (bola)
    - Dasturlash (ota)
        - Web Development (bola)
        - Mobile Development (bola)
    """
    
    # ============ ASOSIY MA'LUMOTLAR ============
    name = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Kategoriya nomi (Dizayn, Dasturlash, Video...)"
    )
    slug = models.SlugField(
        max_length=100, 
        unique=True, 
        blank=True,
        help_text="URL uchun (avtomatik: dizayn, dasturlash). Bo'sh qoldiring - avtomatik to'ladi"
    )
    description = models.TextField(
        blank=True, 
        null=True,
        help_text="Kategoriya haqida qisqacha tavsif"
    )
    icon = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        help_text="Font Awesome icon class (fa-laptop, fa-paint-brush, fa-video)"
    )
    image = models.ImageField(
        upload_to='categories/', 
        blank=True, 
        null=True,
        help_text="Kategoriya rasmi (ixtiyoriy)"
    )
    
    # ============ HIERARCHIK TUZILMA ============
    parent = models.ForeignKey(
        'self',  # O'ziga bog'lanish
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='children',
        help_text="Ota kategoriya (bo'sh bo'lsa - asosiy kategoriya)"
    )
    
    # ============ TARTIB VA STATUS ============
    order = models.IntegerField(
        default=0,
        help_text="Qanday tartibda ko'rsatish (0, 1, 2... kichigi birinchi)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Faolmi? False bo'lsa - ko'rinmaydi"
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
        verbose_name_plural = 'Categories'  # Admin panelda ko'rinishi
        ordering = ['order', 'name']  # Avval order, keyin nom bo'yicha
    
    def save(self, *args, **kwargs):
        """
        Saqlashdan oldin slug yaratish.
        Agar slug bo'sh bo'lsa, name'dan avtomatik yasaydi.
        Misol: "Logo Dizayn" -> "logo-dizayn"
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    def get_products_count(self):
        """
        Bu kategoriyada nechta faol product borligini qaytaradi.
        
        Returns:
            int: Faol productlar soni
        """
        return self.products.filter(is_active=True).count()


class Tag(models.Model):
    """
    Tag Model - Qidiruv taglari
    
    Productlarni teg bilan belgilash va qidirish uchun.
    
    Misol:
    - python
    - django  
    - react
    - logo-design
    - video-editing
    """
    
    # ============ ASOSIY MAYDONLAR ============
    name = models.CharField(
        max_length=50, 
        unique=True,
        help_text="Tag nomi (python, design, mobile)"
    )
    slug = models.SlugField(
        max_length=50, 
        unique=True, 
        blank=True,
        help_text="URL uchun (avtomatik yaratiladi)"
    )
    
    def save(self, *args, **kwargs):
        """
        Slug avtomatik yaratish
        Misol: "Video Editing" -> "video-editing"
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']  # Alifbo bo'yicha


class Product(models.Model):
    """
    Product Model - Asosiy xizmatlar modeli
    
    Bu eng muhim model. Freelancerlar o'z xizmatlarini bu yerda e'lon qiladi.
    
    Misol:
    - "Logo dizayn qilaman" - 100,000 so'm - 3 kun
    - "Django website yasayman" - 500,000 so'm - 1 hafta
    - "Video montaj qilaman" - 200,000 so'm - 5 kun
    
    Har bir product:
    - Freelancerga tegishli
    - Kategoriyasi bor
    - Narxi va topshirish vaqti bor
    - Rasmlar va video bo'lishi mumkin
    - Reviewlar va ratinglar to'planadi
    """
    
    # ============ TOPSHIRISH VAQTI VARIANTLARI ============
    DELIVERY_CHOICES = [
        ('1_day', '1 kun'),
        ('3_days', '3 kun'),
        ('1_week', '1 hafta'),
        ('2_weeks', '2 hafta'),
        ('1_month', '1 oy'),
        ('custom', 'Kelishilgan'),
    ]
    
    # ============ KIM E'LON QILGAN ============
    freelancer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='products',
        help_text="Qaysi freelancer e'lon qilgan"
    )
    
    # ============ KATEGORIYA VA TAGLAR ============
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='products',
        help_text="Qaysi kategoriyaga tegishli"
    )
    tags = models.ManyToManyField(
        Tag, 
        blank=True, 
        related_name='products',
        help_text="Teglar (qidiruv va filter uchun)"
    )
    
    # ============ ASOSIY MA'LUMOTLAR ============
    title = models.CharField(
        max_length=255,
        help_text="Xizmat nomi (Logo dizayn qilaman, Website yasayman)"
    )
    slug = models.SlugField(
        max_length=255, 
        unique=True, 
        blank=True,
        help_text="URL uchun (avtomatik yaratiladi)"
    )
    description = models.TextField(
        help_text="To'liq tavsif. Nimalar qilasiz, qanday qilasiz, nima berasiz"
    )
    short_description = models.CharField(
        max_length=500, 
        blank=True, 
        null=True,
        help_text="Qisqacha tavsif (cards'da ko'rsatish uchun)"
    )
    
    # ============ NARX ============
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Asosiy narx (so'm)"
    )
    min_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        help_text="Minimal narx (agar narx oralig'i bo'lsa)"
    )
    max_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        help_text="Maksimal narx (agar narx oralig'i bo'lsa)"
    )
    
    # ============ TOPSHIRISH ============
    delivery_time = models.CharField(
        max_length=20, 
        choices=DELIVERY_CHOICES, 
        default='1_week',
        help_text="Necha vaqtda topshirasiz"
    )
    delivery_days = models.IntegerField(
        default=7,
        help_text="Topshirish muddati (kunlarda, deadline hisoblash uchun)"
    )
    
    # ============ XUSUSIYATLAR ============
    revision_count = models.IntegerField(
        default=2,
        help_text="Necha marta bepul to'g'irlab berasiz (qayta ko'rib chiqish)"
    )
    features = models.TextField(
        blank=True, 
        null=True,
        help_text="Xizmat nimalarni o'z ichiga oladi (har bir feature yangi qatordan)"
    )
    
    # ============ MEDIA ============
    main_image = models.ImageField(
        upload_to='products/main/',
        help_text="Asosiy rasm (product ko'rinishi, thumbnail)"
    )
    video_url = models.URLField(
        blank=True, 
        null=True,
        help_text="YouTube yoki Vimeo video linki (ixtiyoriy)"
    )
    
    # ============ STATISTIKA ============
    views = models.IntegerField(
        default=0,
        help_text="Necha marta ko'rilgan"
    )
    orders_count = models.IntegerField(
        default=0,
        help_text="Necha marta buyurtma qilingan"
    )
    favorites_count = models.IntegerField(
        default=0,
        help_text="Necha kishi sevimliga qo'shgan"
    )
    
    # ============ STATUS ============
    is_active = models.BooleanField(
        default=True,
        help_text="Faolmi? False bo'lsa - ko'rinmaydi"
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Asosiy sahifada maxsus ko'rsatilsinmi?"
    )
    is_available = models.BooleanField(
        default=True,
        help_text="Hozir mavjudmi? (freelancer band bo'lsa False)"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="E'lon qilingan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
        # Database indexlar (tez qidirish uchun)
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['-views']),
            models.Index(fields=['is_active', '-created_at']),
        ]
    
    def save(self, *args, **kwargs):
        """
        Saqlashdan oldin slug yaratish.
        Agar slug mavjud bo'lsa, oxiriga raqam qo'shadi.
        
        Misol:
        - "Logo dizayn qilaman" -> "logo-dizayn-qilaman"
        - Agar mavjud bo'lsa -> "logo-dizayn-qilaman-1"
        """
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            # Slug unique bo'lishi kerak
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    def get_average_rating(self):
        """
        Productga berilgan o'rtacha ratingni hisoblaydi.
        Barcha reviewlarning o'rtachasini oladi.
        
        Returns:
            float: 0.0 dan 5.0 gacha, agar review yo'q bo'lsa 0
        """
        avg = self.reviews.aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0
    
    def get_reviews_count(self):
        """
        Productga yozilgan jami reviewlar sonini qaytaradi.
        
        Returns:
            int: Reviewlar soni
        """
        return self.reviews.count()
    
    def increment_views(self):
        """
        Ko'rishlar sonini 1 ga oshiradi.
        Har safar product sahifasi ochilganda chaqiriladi.
        
        Misol:
            product = Product.objects.get(id=1)
            product.increment_views()
        """
        self.views += 1
        self.save(update_fields=['views'])


class ProductImage(models.Model):
    """
    Product Image Model - Product qo'shimcha rasmlari
    
    Bir product ko'p rasmlarga ega bo'lishi mumkin (gallery).
    Asosiy rasm Product.main_image, qolgan rasmlar shu yerda.
    
    Misol:
    - Logo dizayn productda 5 ta turli logo namunasi
    - Website productda 10 ta screenshot
    """
    
    # ============ QAYSI PRODUCTGA TEGISHLI ============
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='images',
        help_text="Qaysi productning rasmi"
    )
    
    # ============ RASM ============
    image = models.ImageField(
        upload_to='products/gallery/',
        help_text="Qo'shimcha rasm (gallery uchun)"
    )
    
    # ============ TARTIB ============
    order = models.IntegerField(
        default=0,
        help_text="Tartib raqami (qaysi birinchi ko'rsatilsin: 0, 1, 2...)"
    )
    alt_text = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Rasm tavsifi (SEO uchun)"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Qo'shilgan vaqt"
    )
    
    class Meta:
        ordering = ['order', 'created_at']  # Tartib bo'yicha
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"
    
    def __str__(self):
        return f"{self.product.title} - Image {self.order}"


class Review(models.Model):
    """
    Review Model - Product baholash va sharh
    
    Client buyurtma qilgandan va product topshirilgandan keyin review yozadi.
    3 xil rating beriladi:
    1. Umumiy rating (1-5 yulduz)
    2. Aloqa rating (communication)
    3. Sifat rating (quality)
    4. Topshirish rating (delivery)
    
    Freelancer javob yozishi mumkin (response).
    """
    
    # ============ ASOSIY BOG'LANISHLAR ============
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='reviews',
        help_text="Qaysi productga review"
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='written_reviews',
        help_text="Kim yozdi (client)"
    )
    order = models.ForeignKey(
        'orders.Order', 
        on_delete=models.CASCADE, 
        related_name='product_review', 
        null=True,
        help_text="Qaysi buyurtma uchun (bir buyurtmaga bir review)"
    )
    
    # ============ UMUMIY RATING ============
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Umumiy baho (1-5 yulduz)"
    )
    
    # ============ REVIEW MATNI ============
    title = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Review sarlavhasi (ixtiyoriy)"
    )
    content = models.TextField(
        help_text="Review matni (batafsil fikr-mulohaza)"
    )
    
    # ============ BATAFSIL RATINGLAR ============
    communication_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
        help_text="Aloqa bahosi (1-5) - qanchalik yaxshi muloqot qildi"
    )
    quality_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
        help_text="Sifat bahosi (1-5) - ish sifati qanday"
    )
    delivery_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
        help_text="Topshirish bahosi (1-5) - vaqtida topshirdimi"
    )
    
    # ============ FREELANCER JAVOBI ============
    response = models.TextField(
        blank=True, 
        null=True,
        help_text="Freelancer javobi (rahmat, izoh)"
    )
    response_date = models.DateTimeField(
        blank=True, 
        null=True,
        help_text="Javob yozilgan vaqt"
    )
    
    # ============ STATISTIKA ============
    helpful_count = models.IntegerField(
        default=0,
        help_text="Necha kishi 'foydali' deb belgilagan"
    )
    
    # ============ STATUS ============
    is_verified = models.BooleanField(
        default=False,
        help_text="Tasdiqlangan reviewmi? (buyurtma haqiqatan topshirilganmi)"
    )
    is_visible = models.BooleanField(
        default=True,
        help_text="Ko'rsatilsinmi? (False bo'lsa - yashirin)"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yozilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
        # Bir product, bir user, bir order uchun faqat 1 ta review
        unique_together = ['product', 'user', 'order']
    
    def __str__(self):
        return f"{self.user.username} - {self.product.title} ({self.rating}⭐)"


class Favorite(models.Model):
    """
    Favorite Model - Sevimli productlar
    
    Har bir user sevimli productlarni saqlay oladi.
    Keyinchalik qaytib ko'rish yoki buyurtma qilish uchun.
    
    Misol:
    - User1 5 ta productni sevimliga qo'shdi
    - User2 10 ta productni sevimliga qo'shdi
    """
    
    # ============ ASOSIY BOG'LANISHLAR ============
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='favorites',
        help_text="Kimning sevimli ro'yxati"
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='favorited_by',
        help_text="Qaysi product sevimliga qo'shilgan"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Qo'shilgan vaqt"
    )
    
    class Meta:
        # Bir user bir productni faqat 1 marta sevimliga qo'sha oladi
        unique_together = ['user', 'product']
        ordering = ['-created_at']  # Eng yangilari birinchi
    
    def __str__(self):
        return f"{self.user.username} - {self.product.title}"


class Comment(models.Model):
    """
    Comment Model - Product savol-javob (Q&A)
    
    Clientlar productga savol berishi mumkin.
    Freelancer yoki boshqalar javob yozishi mumkin (reply).
    
    Hierarchik tuzilma:
    - Savol (parent=None)
        - Javob 1 (parent=Savol)
        - Javob 2 (parent=Savol)
            - Javobga javob (parent=Javob 2)
    """
    
    # ============ ASOSIY BOG'LANISHLAR ============
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='comments',
        help_text="Qaysi productga comment"
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='comments',
        help_text="Kim yozdi"
    )
    
    # ============ HIERARCHIK TUZILMA ============
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='replies',
        help_text="Qaysi commentga javob (bo'sh bo'lsa - asosiy comment)"
    )
    
    # ============ COMMENT MATNI ============
    content = models.TextField(
        help_text="Comment yoki savol matni"
    )
    
    # ============ STATUS ============
    is_visible = models.BooleanField(
        default=True,
        help_text="Ko'rsatilsinmi? (spam bo'lsa False)"
    )
    
    # ============ VAQT ============
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Yozilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Oxirgi tahrirlangan vaqt"
    )
    
    class Meta:
        ordering = ['-created_at']  # Eng yangilari birinchi
    
    def __str__(self):
        return f"{self.user.username} - {self.product.title}"
    
    def get_replies_count(self):
        """
        Bu commentga nechta javob yozilganligini qaytaradi.
        
        Returns:
            int: Javoblar soni
        """
        return self.replies.filter(is_visible=True).count()