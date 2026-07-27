from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SportViewSet, 
    CategoryTemplateViewSet, 
    EventViewSet, 
    EventCategoryViewSet
)

router = DefaultRouter()
router.register(r'sports', SportViewSet, basename='sport')
router.register(r'category-templates', CategoryTemplateViewSet, basename='category-template')
router.register(r'events', EventViewSet, basename='event')
router.register(r'event-categories', EventCategoryViewSet, basename='event-category')

urlpatterns = [
    path('', include(router.urls)),
]