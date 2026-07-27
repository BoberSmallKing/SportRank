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
    ResendCodeView,
    ForgotPasswordView,
    ResetPasswordView,
    LinkCoachView
)

urlpatterns = [
    # Auth
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'), 
    path('register/', UserRegisterView.as_view(), name='register'),
    path('verify-code/', VerifyCodeView.as_view(), name='verify-code'),
    path('resend-code/', ResendCodeView.as_view(), name='resend-code'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    
    # Profiles
    path('me/', UserProfileView.as_view(), name='user-me'),
    path('me/athlete/', AthleteProfileMeView.as_view(), name='athlete-me'),
    path('me/coach/', CoachProfileMeView.as_view(), name='coach-me'),
    path('me/organizer/', OrganizerProfileMeView.as_view(), name='organizer-me'),
    path('me/athlete/link-coach/', LinkCoachView.as_view(), name='link-coach'),
    
    # Handbooks
    path('regions/', RegionListView.as_view(), name='region-list'),
    path('cities/', CityListView.as_view(), name='city-list'),
]