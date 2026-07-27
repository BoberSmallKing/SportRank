from rest_framework import status, generics, permissions, views
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

from .models import Region, City, AthleteProfile, CoachProfile, OrganizerProfile
from .serializers import (
    RegionSerializer, 
    CitySerializer, 
    AthleteProfileSerializer, 
    CoachProfileSerializer, 
    OrganizerProfileSerializer, 
    UserRegistrationSerializer, 
    VerifyCodeSerializer, 
    UserProfileSerializer,
    CustomTokenObtainPairSerializer,
    ResendCodeSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
    AttachCoachSerializer
)

User = get_user_model()


class UserRegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


class VerifyCodeView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = VerifyCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        result = serializer.save()
        
        return Response(
            {
                "message": "Аккаунт успешно активирован!",
                "tokens": {
                    "access": result["access"],
                    "refresh": result["refresh"],
                },
                "user": UserProfileSerializer(result["user"], context={'request': request}).data
            },
            status=status.HTTP_200_OK
        )


class ResendCodeView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = ResendCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Новый код подтверждения успешно отправлен на ваш Email."},
            status=status.HTTP_200_OK
        )

class ForgotPasswordView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Код для сброса пароля отправлен на ваш Email."},
            status=status.HTTP_200_OK
        )

class ResetPasswordView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Пароль успешно изменен. Теперь вы можете войти с новым паролем."},
            status=status.HTTP_200_OK
        )
        
class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return User.objects.select_related(
            'athlete_profile', 
            'coach_profile', 
            'organizer_profile', 
            'city', 
            'city__region'
        ).get(pk=self.request.user.pk)


class AthleteProfileMeView(generics.RetrieveUpdateAPIView):
    serializer_class = AthleteProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return get_object_or_404(
            AthleteProfile.objects.select_related('user', 'coach', 'coach__user'), 
            user=self.request.user
        )


class CoachProfileMeView(generics.RetrieveUpdateAPIView):
    serializer_class = CoachProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return get_object_or_404(
            CoachProfile.objects.select_related('user'), 
            user=self.request.user
        )

class LinkCoachView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # 1. Проверяем, что запрос делает именно спортсмен
        athlete_profile = getattr(request.user, 'athlete_profile', None)
        if not athlete_profile:
            raise PermissionDenied("Только пользователи с профилем спортсмена могут привязывать тренера.")

        # 2. Валидируем инвайт-код через специальный сериализатор
        serializer = AttachCoachSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # validate_invite_code возвращает уже найденный объект CoachProfile
        coach = serializer.validated_data['invite_code']

        # 3. Привязываем тренера и автоматически подтягиваем название клуба (если не заполнено)
        athlete_profile.coach = coach
        if not athlete_profile.club_name and coach.club_name:
            athlete_profile.club_name = coach.club_name
            
        athlete_profile.save()

        # 4. Возвращаем обновленные данные спортсмена
        response_serializer = AthleteProfileSerializer(athlete_profile)
        return Response(
            {
                "message": f"Вы успешно привязаны к тренеру: {getattr(coach.user, 'full_name', coach.id)}",
                "athlete": response_serializer.data
            },
            status=status.HTTP_200_OK
        )


class OrganizerProfileMeView(generics.RetrieveUpdateAPIView):
    serializer_class = OrganizerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return get_object_or_404(OrganizerProfile, user=self.request.user)


class RegionListView(generics.ListAPIView):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer
    permission_classes = [permissions.AllowAny]


class CityListView(generics.ListAPIView):
    serializer_class = CitySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = City.objects.all().select_related('region')
        region_id = self.request.query_params.get('region')
        if region_id:
            queryset = queryset.filter(region_id=region_id)
        return queryset