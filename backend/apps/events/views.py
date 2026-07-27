from rest_framework import viewsets, permissions, filters
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend

from .permissions import IsEventOrganizer
from .models import (
    Sport, 
    CategoryTemplate, 
    Event, 
    EventCategory, 
)
from .serializers import (
    SportSerializer, 
    CategoryTemplateSerializer, 
    EventSerializer, 
    EventCategorySerializer, 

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