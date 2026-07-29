import secrets
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.conf import settings
from .managers import UserManager 


import random
from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

class EmailConfirmationCode(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='confirmation_codes'
    )
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Код подтверждения Email"
        verbose_name_plural = "Коды подтверждения Email"

    @classmethod
    def generate_code(cls, user):
        code = str(random.randint(100000, 999999))
        return cls.objects.create(user=user, code=code)

    def is_valid(self):
        now = timezone.now()
        return now <= self.created_at + timedelta(minutes=15)


class Region(models.Model):
    FEDERAL_DISTRICT_CHOICES = [
        ('cfo', 'Центральный ФО'),
        ('szfo', 'Северо-Западный ФО'),
        ('yvfo', 'Южный ФО'),
        ('skfo', 'Северо-Кавказский ФО'),
        ('pfo', 'Приволжский ФО'),
        ('ural', 'Уральский ФО'),
        ('sib', 'Сибирский ФО'),
        ('dfo', 'Дальневосточный ФО'),
    ]

    name = models.CharField(
        max_length=100, 
        unique=True, 
        verbose_name="Название субъекта РФ",
        help_text="Например: Московская область, Республика Татарстан, г. Москва"
    )
    federal_district = models.CharField(
        max_length=10, 
        choices=FEDERAL_DISTRICT_CHOICES, 
        blank=True,
        verbose_name="Федеральный округ"
    )

    class Meta:
        verbose_name = "Регион"
        verbose_name_plural = "Регионы"
        ordering = ['name']

    def __str__(self):
        if self.federal_district:
            return f"{self.name} ({self.get_federal_district_display()})"
        return self.name


class City(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название города")
    region = models.ForeignKey(
        Region,
        on_delete=models.CASCADE,
        related_name='cities',
        verbose_name="Регион"
    )

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Города"
        ordering = ['name']
        unique_together = ('name', 'region')

    def __str__(self):
        return f"{self.name} ({self.region.name})"


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name="Email")
    
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    middle_name = models.CharField(max_length=50, blank=True, verbose_name="Отчество")
    
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Аватар")
    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name="Город проживания"
    )

    is_active = models.BooleanField(default=False, verbose_name="Активен")
    is_staff = models.BooleanField(default=False, verbose_name="Персонал")
    is_approved = models.BooleanField(default=False, verbose_name="Подтвержден модератором")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.email} ({self.full_name})"

    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.last_name} {self.first_name} {self.middle_name}".strip()
        return f"{self.last_name} {self.first_name}".strip()

    @property
    def is_athlete(self):
        return hasattr(self, 'athlete_profile')

    @property
    def is_coach(self):
        return hasattr(self, 'coach_profile')

    @property
    def is_organizer(self):
        return hasattr(self, 'organizer_profile')


class AthleteProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='athlete_profile',
        verbose_name="Пользователь"
    )
    
    gender = models.CharField(
        max_length=10, 
        choices=[('male', 'Мужской'), ('female', 'Женский')],
        verbose_name="Пол"
    )
    preferred_category = models.ForeignKey(
        'events.CategoryTemplate',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='athletes',
        verbose_name="Предпочтительная весовая/возрастная категория"
    )
    
    rating_points = models.IntegerField(default=0, verbose_name="Очки рейтинга")
    coach = models.ForeignKey(
        'CoachProfile', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='athletes',
        verbose_name="Тренер"
    )
    club_name = models.CharField(max_length=100, blank=True, verbose_name="Спортивный клуб / Школа")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Профиль спортсмена"
        verbose_name_plural = "Профили спортсменов"

    def __str__(self):
        return f"Спортсмен: {self.user.full_name} (Рейтинг: {self.rating_points})"


class CoachProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='coach_profile',
        verbose_name="Пользователь"
    )
    
    club_name = models.CharField(max_length=100, blank=True, verbose_name="Клуб / Секция")
    licence_number = models.CharField(max_length=50, blank=True, verbose_name="Номер тренерской лицензии")
    experience_years = models.PositiveIntegerField(default=0, verbose_name="Стаж работы (лет)")
    
    invite_code = models.CharField(max_length=10, unique=True, blank=True, verbose_name="Промокод для учеников")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Профиль тренера"
        verbose_name_plural = "Профили тренеров"
        
    def save(self, *args, **kwargs):
        if not self.invite_code:
            while True:
                code = secrets.token_urlsafe(6).upper().replace('-', '').replace('_', '')[:8]
                if not CoachProfile.objects.filter(invite_code=code).exists():
                    self.invite_code = code
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Тренер: {self.user.full_name}"


class OrganizerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organizer_profile',
        verbose_name="Пользователь"
    )
    
    organization_name = models.CharField(
        max_length=150, 
        blank=True, 
        verbose_name="Название организации / Федерации"
    )
    
    is_verified_federation = models.BooleanField(
        default=False, 
        verbose_name="Аккредитованная федерация"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Профиль организатора"
        verbose_name_plural = "Профили организаторов"

    def __str__(self):
        return f"Организатор: {self.organization_name or self.user.full_name}"