from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegisterView,
    VerifyCodeView,
    LoginView,
    UserProfileView,
    AthleteProfileMeView,
    CoachProfileMeView,
    OrganizerProfileMeView,
    RegionListView,
    CityListView,
)

urlpatterns = [
    # Auth
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'), 
    path('register/', UserRegisterView.as_view(), name='register'),
    path('verify-code/', VerifyCodeView.as_view(), name='verify-code'),
    
    # Profiles
    path('me/', UserProfileView.as_view(), name='user-me'),
    path('me/athlete/', AthleteProfileMeView.as_view(), name='athlete-me'),
    path('me/coach/', CoachProfileMeView.as_view(), name='coach-me'),
    path('me/organizer/', OrganizerProfileMeView.as_view(), name='organizer-me'),
    
    # Handbooks
    path('regions/', RegionListView.as_view(), name='region-list'),
    path('cities/', CityListView.as_view(), name='city-list'),
]