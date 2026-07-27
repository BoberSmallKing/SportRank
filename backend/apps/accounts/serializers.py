from django.db import transaction
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.mail import send_mail
from django.conf import settings
from .models import EmailConfirmationCode, AthleteProfile, CoachProfile, OrganizerProfile, City, Region

User = get_user_model()


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ('id', 'name', 'federal_district')


class CitySerializer(serializers.ModelSerializer):
    region_details = RegionSerializer(source='region', read_only=True)

    class Meta:
        model = City
        fields = ('id', 'name', 'region', 'region_details')


class AthleteProfileSerializer(serializers.ModelSerializer):
    rating_points = serializers.IntegerField(read_only=True)
    
    coach_info = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = AthleteProfile
        fields = (
            'id',
            'gender',
            'weight_kg',
            'rating_points',
            'coach',        
            'coach_info',   
            'region',
            'club_name',
            'created_at',
        )
        read_only_fields = ('coach', 'created_at')

    def get_coach_info(self, obj):
        if not obj.coach:
            return None
        return {
            'id': obj.coach.id,
            'full_name': getattr(obj.coach.user, 'full_name', f"Тренер #{obj.coach.id}"),
            'club_name': obj.coach.club_name,
        }


class CoachProfileSerializer(serializers.ModelSerializer):
    invite_code = serializers.CharField(read_only=True)
    
    class Meta:
        model = CoachProfile
        fields = (
            'id',
            'club_name',
            'licence_number',
            'experience_years',
            'invite_code',
            'created_at',
        )
        read_only_fields = ('created_at',)


class AttachCoachSerializer(serializers.Serializer):
    invite_code = serializers.CharField(
        max_length=10, 
        required=True, 
        help_text="Промокод тренера (например, A4F8K2M1)"
    )

    def validate_invite_code(self, value):
        code = value.strip().upper()
        try:
            coach = CoachProfile.objects.select_related('user').get(invite_code=code)
        except CoachProfile.DoesNotExist:
            raise serializers.ValidationError("Тренер с таким инвайт-кодом не найден.")
        
        return coach  

class OrganizerProfileSerializer(serializers.ModelSerializer):
    is_verified_federation = serializers.BooleanField(read_only=True)

    class Meta:
        model = OrganizerProfile
        fields = (
            'id',
            'organization_name',
            'is_verified_federation',
        )


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    password_confirm = serializers.CharField(write_only=True)

    is_athlete = serializers.BooleanField(write_only=True, required=False, default=False)
    is_coach = serializers.BooleanField(write_only=True, required=False, default=False)
    is_organizer = serializers.BooleanField(write_only=True, required=False, default=False)

    class Meta:
        model = User
        fields = (
            'email',
            'password',
            'password_confirm',
            'first_name',
            'last_name',
            'is_athlete',
            'is_coach',
            'is_organizer',
        )

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {"password": "Пароли не совпадают."}
            )

        if not (attrs.get('is_athlete') or attrs.get('is_coach') or attrs.get('is_organizer')):
            raise serializers.ValidationError(
                {"roles": "Выберите хотя бы одну роль при регистрации."}
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        is_athlete = validated_data.pop('is_athlete', False)
        is_coach = validated_data.pop('is_coach', False)
        is_organizer = validated_data.pop('is_organizer', False)

        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
        )

        if is_athlete:
            AthleteProfile.objects.create(user=user)
        if is_coach:
            CoachProfile.objects.create(user=user)
        if is_organizer:
            OrganizerProfile.objects.create(user=user)

        confirmation = EmailConfirmationCode.generate_code(user)

        send_mail(
            subject="Код подтверждения регистрации",
            message=(
                f"Здравствуйте, {user.first_name}!\n\n"
                f"Ваш код для активации аккаунта: {confirmation.code}\n\n"
                f"Код действителен в течение 15 минут."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return user


class VerifyCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)

    def validate(self, attrs):
        email = attrs.get('email')
        code = attrs.get('code')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "Пользователь с таким email не найден."})

        if user.is_active:
            raise serializers.ValidationError({"email": "Аккаунт уже активирован."})

        confirmation = EmailConfirmationCode.objects.filter(
            user=user, 
            code=code
        ).order_by('-created_at').first()

        if not confirmation:
            raise serializers.ValidationError({"code": "Неверный код подтверждения."})

        if not confirmation.is_valid():
            raise serializers.ValidationError({"code": "Срок действия кода истек. Запросите новый."})

        attrs['user'] = user
        attrs['confirmation'] = confirmation
        return attrs

    def save(self, **kwargs):
        user = self.validated_data['user']

        user.is_active = True
        user.save()

        EmailConfirmationCode.objects.filter(user=user).delete()

        refresh = RefreshToken.for_user(user)

        return {
            "user": user,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

class ResendCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate(self, attrs):
        email = attrs.get('email')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "Пользователь с таким email не найден."})

        if user.is_active:
            raise serializers.ValidationError({"email": "Аккаунт уже активирован. Вы можете войти."})

        attrs['user'] = user
        return attrs

    @transaction.atomic
    def save(self, **kwargs):
        user = self.validated_data['user']

        EmailConfirmationCode.objects.filter(user=user).delete()

        confirmation = EmailConfirmationCode.generate_code(user)

        send_mail(
            subject="Новый код подтверждения",
            message=(
                f"Здравствуйте, {user.first_name}!\n\n"
                f"Ваш новый код для активации аккаунта: {confirmation.code}\n\n"
                f"Код действителен в течение 15 минут."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return confirmation
    
    
class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Пользователь с таким email не найден.")
        return value

    @transaction.atomic
    def save(self, **kwargs):
        email = self.validated_data['email']
        user = User.objects.get(email=email)

        # Удаляем предыдущие неиспользованные коды
        EmailConfirmationCode.objects.filter(user=user).delete()

        # Генерируем новый код
        confirmation = EmailConfirmationCode.generate_code(user)

        # Отправляем письмо
        send_mail(
            subject="Восстановление пароля",
            message=(
                f"Здравствуйте, {user.first_name}!\n\n"
                f"Ваш код для сброса пароля: {confirmation.code}\n\n"
                f"Код действителен в течение 15 минут.\n"
                f"Если вы не запрашивали сброс пароля, просто проигнорируйте это письмо."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return confirmation


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)
    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email')
        code = attrs.get('code')
        new_password = attrs.get('new_password')
        new_password_confirm = attrs.get('new_password_confirm')

        # 1. Проверка совпадения паролей
        if new_password != new_password_confirm:
            raise serializers.ValidationError(
                {"new_password": "Пароли не совпадают."}
            )

        # 2. Проверка пользователя
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "Пользователь с таким email не найден."})

        # 3. Проверка кода
        confirmation = EmailConfirmationCode.objects.filter(
            user=user,
            code=code
        ).order_by('-created_at').first()

        if not confirmation:
            raise serializers.ValidationError({"code": "Неверный код подтверждения."})

        if not confirmation.is_valid():
            raise serializers.ValidationError({"code": "Срок действия кода истек. Запросите новый."})

        attrs['user'] = user
        return attrs

    def save(self, **kwargs):
        user = self.validated_data['user']
        new_password = self.validated_data['new_password']

        # Устанавливаем и хешируем новый пароль
        user.set_password(new_password)
        user.save()

        # Удаляем использованный код
        EmailConfirmationCode.objects.filter(user=user).delete()

        return user    



class UserProfileSerializer(serializers.ModelSerializer):
    athlete_profile = AthleteProfileSerializer(read_only=True)
    coach_profile = CoachProfileSerializer(read_only=True)
    organizer_profile = OrganizerProfileSerializer(read_only=True)
    city_details = CitySerializer(source='city', read_only=True)

    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'first_name',
            'last_name',
            'middle_name',
            'birth_date',
            'avatar',
            'city',
            'city_details',
            'is_athlete',     
            'is_coach',
            'is_organizer',
            'athlete_profile', 
            'coach_profile',
            'organizer_profile',
        )
        read_only_fields = ('email',)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserProfileSerializer(self.user, context=self.context).data
        return data