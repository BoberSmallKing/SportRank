from django.db import models
from django.conf import settings

class Sport(models.Model):
    name = models.CharField("Вид спорта", max_length=100, unique=True)

    class Meta:
        verbose_name = "Вид спорта"
        verbose_name_plural = "Виды спорта"

    def __str__(self):
        return self.name


class CategoryTemplate(models.Model):
    class Gender(models.TextChoices):
        MALE = 'MALE', 'Мужчины / Мальчики'
        FEMALE = 'FEMALE', 'Женщины / Девочки'
        MIXED = 'MIXED', 'Смешанная'

    class WeightType(models.TextChoices):
        BEFORE = 'BEFORE', 'До'
        AFTER = 'AFTER', 'Свыше'

    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name="templates")
    age_group_name = models.CharField("Возрастная группа", max_length=100, help_text="Например: Юноши 14-15 лет")
    gender = models.CharField("Пол", max_length=10, choices=Gender.choices, default=Gender.MALE)
    
    min_age = models.PositiveSmallIntegerField("Мин. возраст", null=True, blank=True)
    max_age = models.PositiveSmallIntegerField("Макс. возраст", null=True, blank=True)
    
    weight_type = models.CharField("Тип ограничения", max_length=10, choices=WeightType.choices, default=WeightType.BEFORE)
    weight = models.DecimalField("Вес (кг)", max_digits=5, decimal_places=2)

    class Meta:
        verbose_name = "Шаблон категории"
        verbose_name_plural = "Шаблоны категорий"

    def __str__(self):
        type_display = self.get_weight_type_display().lower()
        return f"[{self.sport.name}] {self.age_group_name} — {type_display} {self.weight} кг"


class Event(models.Model):
    organizer = models.ForeignKey('accounts.OrganizerProfile', on_delete=models.CASCADE, related_name="events")
    sport = models.ForeignKey(Sport, on_delete=models.SET_NULL, null=True, verbose_name="Вид спорта")
    city = models.ForeignKey('accounts.City', on_delete=models.SET_NULL, null=True, verbose_name="Город")
    
    title = models.CharField("Название турнира", max_length=200)
    description = models.TextField("Описание", blank=True)
    location = models.CharField("Место проведения (адрес)", max_length=255)
    
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания")
    registration_deadline = models.DateTimeField("Крайний срок регистрации")
    entry_fee = models.DecimalField("Стартовый взнос (руб)", max_digits=8, decimal_places=2, default=0.00)

    class Meta:
        verbose_name = "Мероприятие"
        verbose_name_plural = "Мероприятия"

    def __str__(self):
        return self.title


class EventCategory(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="categories")
    
    age_group_name = models.CharField("Возрастная группа", max_length=100)
    gender = models.CharField("Пол", max_length=10, choices=CategoryTemplate.Gender.choices)
    
    min_age = models.PositiveSmallIntegerField("Мин. возраст", null=True, blank=True)
    max_age = models.PositiveSmallIntegerField("Макс. возраст", null=True, blank=True)

    weight_type = models.CharField("Тип ограничения", max_length=10, choices=CategoryTemplate.WeightType.choices)
    weight = models.DecimalField("Вес (кг)", max_digits=5, decimal_places=2)

    class Meta:
        verbose_name = "Категория турнира"
        verbose_name_plural = "Категории турнира"

    def __str__(self):
        type_display = self.get_weight_type_display().lower()
        return f"{self.age_group_name} ({type_display} {self.weight} кг)"
    

class Application(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="applications",
        verbose_name="Турнир"
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
        verbose_name="Владелец заявки"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата изменения"
    )

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ["-created_at"]
        unique_together = ("event", "owner")

    def __str__(self):
        return f"{self.owner.full_name} → {self.event.title}"


class ApplicationEntry(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="entries",
        verbose_name="Заявка"
    )

    athlete = models.ForeignKey(
        'accounts.AthleteProfile',
        on_delete=models.CASCADE,
        related_name="application_entries",
        verbose_name="Спортсмен"
    )

    category = models.ForeignKey(
        EventCategory,
        on_delete=models.CASCADE,
        related_name="application_entries",
        verbose_name="Категория"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата добавления"
    )

    class Meta:
        verbose_name = "Участник заявки"
        verbose_name_plural = "Участники заявки"
        constraints = [
            models.UniqueConstraint(
                fields=["application", "athlete"],
                name="unique_athlete_in_application"
            )
        ]   

    def __str__(self):
        return (
            f"{self.athlete.user.full_name} "
            f"({self.category})"
        )