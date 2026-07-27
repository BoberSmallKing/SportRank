from rest_framework import serializers
from .models import (
    Sport, 
    CategoryTemplate, 
    Event, 
    EventCategory, 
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
        
        # Автоматически проставляем организатора из профиля текущего юзера
        request = self.context.get('request')
        if request and hasattr(request.user, 'organizer_profile'):
            validated_data['organizer'] = request.user.organizer_profile

        event = super().create(validated_data)

        # Авто-создание категорий из шаблона при создании турнира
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