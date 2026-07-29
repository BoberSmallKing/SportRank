from rest_framework import serializers
from django.utils import timezone
from .models import (
    Sport, 
    CategoryTemplate, 
    Event, 
    EventCategory, 
    Application,
    ApplicationEntry
)


class SportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sport
        fields = ('id', 'name')


class CategoryTemplateSerializer(serializers.ModelSerializer):
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    weight_type_display = serializers.CharField(source='get_weight_type_display', read_only=True)

    class Meta:
        model = CategoryTemplate
        fields = (
            'id', 
            'sport', 
            'age_group_name', 
            'gender', 
            'gender_display',
            'min_age', 
            'max_age', 
            'weight_type', 
            'weight_type_display',
            'weight'
        )


class EventCategorySerializer(serializers.ModelSerializer):
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    weight_type_display = serializers.CharField(source='get_weight_type_display', read_only=True)

    class Meta:
        model = EventCategory
        fields = (
            'id', 
            'event', 
            'age_group_name', 
            'gender', 
            'gender_display',
            'min_age', 
            'max_age', 
            'weight_type', 
            'weight_type_display',
            'weight'
        )


class EventSerializer(serializers.ModelSerializer):
    categories = EventCategorySerializer(many=True, read_only=True)
    apply_template = serializers.BooleanField(
        write_only=True, 
        default=False, 
        help_text="Если true, автоматически скопирует категории из шаблона вида спорта"
    )

    class Meta:
        model = Event
        fields = (
            'id', 
            'organizer', 
            'sport', 
            'city', 
            'title', 
            'description', 
            'location', 
            'start_date', 
            'end_date', 
            'registration_deadline', 
            'entry_fee',
            'apply_template',
            'categories'
        )
        read_only_fields = ('organizer',)

    def create(self, validated_data):
        apply_template = validated_data.pop('apply_template', False)
        
        request = self.context.get('request')
        if request and hasattr(request.user, 'organizer_profile'):
            validated_data['organizer'] = request.user.organizer_profile

        event = super().create(validated_data)

        if apply_template and event.sport:
            templates = CategoryTemplate.objects.filter(sport=event.sport)
            categories_to_create = [
                EventCategory(
                    event=event,
                    age_group_name=tmpl.age_group_name,
                    gender=tmpl.gender,
                    min_age=tmpl.min_age,
                    max_age=tmpl.max_age,
                    weight_type=tmpl.weight_type,
                    weight=tmpl.weight
                )
                for tmpl in templates
            ]
            EventCategory.objects.bulk_create(categories_to_create)

        return event


class ApplicationEntrySerializer(serializers.ModelSerializer):
    athlete_name = serializers.CharField(
        source="athlete.user.full_name",
        read_only=True,
    )

    category_name = serializers.SerializerMethodField()

    class Meta:
        model = ApplicationEntry
        fields = (
            "id",
            "athlete",
            "athlete_name",
            "category",
            "category_name",
            "created_at",
        )

    def get_category_name(self, obj):
        return str(obj.category)


class ApplicationSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(
        source="owner.full_name",
        read_only=True,
    )

    event_title = serializers.CharField(
        source="event.title",
        read_only=True,
    )

    entries = ApplicationEntrySerializer(
        many=True,
        read_only=True,
    )

    athletes_count = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = (
            "id",
            "event",
            "event_title",
            "owner",
            "owner_name",
            "athletes_count",
            "entries",
            "created_at",
            "updated_at",
        )

    def get_athletes_count(self, obj):
        return obj.entries.count()


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = (
            "id",
            "event",
        )
        read_only_fields = ("id",)

    def validate_event(self, event):
        if timezone.now() > event.registration_deadline:
            raise serializers.ValidationError(
                "Регистрация на турнир завершена."
            )
        return event

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return Application.objects.create(**validated_data)


class ApplicationEntryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationEntry
        fields = (
            "id",
            "application",
            "athlete",
            "category",
        )

    def validate(self, attrs):
        request = self.context["request"]
        user = request.user

        application = attrs["application"]
        athlete = attrs["athlete"]
        category = attrs["category"]

        # Проверяем владельца заявки
        if application.owner != user:
            raise serializers.ValidationError(
                "Вы не являетесь владельцем этой заявки."
            )

        # Категория должна принадлежать турниру
        if category.event != application.event:
            raise serializers.ValidationError(
                "Категория не принадлежит выбранному турниру."
            )

        # Тренер может добавлять только своих спортсменов
        if user.is_coach:
            if athlete.coach != user.coach_profile:
                raise serializers.ValidationError(
                    "Этот спортсмен не прикреплен к вам."
                )

        # Спортсмен может добавить только себя
        elif user.is_athlete:
            if athlete.user != user:
                raise serializers.ValidationError(
                    "Вы можете добавить только себя."
                )

        else:
            raise serializers.ValidationError(
                "Создавать заявки могут только спортсмены или тренеры."
            )

        return attrs