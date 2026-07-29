from rest_framework import viewsets, permissions, filters
from django.db.models import Prefetch
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend

from .permissions import IsEventOrganizer
from .models import (
    Sport, 
    CategoryTemplate, 
    Event, 
    EventCategory,
    Application,
    ApplicationEntry
)
from .serializers import (
    SportSerializer, 
    CategoryTemplateSerializer, 
    EventSerializer, 
    EventCategorySerializer, 
    ApplicationSerializer,
    ApplicationCreateSerializer,
    ApplicationEntrySerializer,
    ApplicationEntryCreateSerializer,

)


class SportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Sport.objects.all()
    serializer_class = SportSerializer
    permission_classes = [permissions.AllowAny]


class CategoryTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CategoryTemplate.objects.all().select_related('sport')
    serializer_class = CategoryTemplateSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['sport', 'gender']


class EventViewSet(viewsets.ModelViewSet):

    queryset = Event.objects.all() \
        .select_related('sport', 'city', 'organizer') \
        .prefetch_related('categories') \
        .order_by('-start_date')
    
    serializer_class = EventSerializer
    permission_classes = [IsEventOrganizer]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['sport', 'city']
    search_fields = ['title', 'description', 'location']

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(organizer=user.organizer_profile)


class EventCategoryViewSet(viewsets.ModelViewSet):
    queryset = EventCategory.objects.all().select_related('event', 'event__organizer')
    serializer_class = EventCategorySerializer
    permission_classes = [IsEventOrganizer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['event']

    def perform_create(self, serializer):
        event = serializer.validated_data.get('event')
        
        if event and event.organizer != self.request.user.organizer_profile:
            raise PermissionDenied("Вы не можете создавать категории для чужого турнира.")
            
        serializer.save()
        
        
class ApplicationViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        queryset = (
            Application.objects
            .select_related('event', 'owner')
            .prefetch_related(
                Prefetch(
                    'entries',
                    queryset=ApplicationEntry.objects.select_related(
                        'athlete__user',
                        'category'
                    )
                )
            )
        )

        # Организатор видит заявки только своих турниров
        if user.is_organizer:
            return queryset.filter(
                event__organizer=user.organizer_profile
            )

        # Тренер и спортсмен видят только свои заявки
        return queryset.filter(owner=user)

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        if instance.owner != self.request.user:
            raise PermissionDenied(
                'Вы можете удалить только свою заявку.'
            )
        instance.delete()
        
class ApplicationEntryViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        queryset = (
            ApplicationEntry.objects
            .select_related(
                'application',
                'athlete__user',
                'category',
            )
        )

        if user.is_organizer:
            return queryset.filter(
                application__event__organizer=user.organizer_profile
            )

        return queryset.filter(application__owner=user)

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationEntryCreateSerializer
        return ApplicationEntrySerializer

    def perform_destroy(self, instance):
        if instance.application.owner != self.request.user:
            raise PermissionDenied(
                'Вы можете удалить только своих спортсменов из заявки.'
            )
        instance.delete()