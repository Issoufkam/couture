from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import CustomUser, StaffProfile, DeviceToken


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'telephone', 'username', 'email', 'role', 'commune', 'adresse']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = CustomUser
        fields = ['telephone', 'username', 'email', 'password', 'role', 'commune', 'adresse']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = CustomUser.USERNAME_FIELD

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        return data


class StaffProfileSerializer(serializers.ModelSerializer):
    """Serializer pour le profil complet d'un artisan."""
    telephone = serializers.CharField(source='user.telephone', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    commune = serializers.CharField(source='user.commune', read_only=True)
    user_id = serializers.UUIDField(source='user.id', read_only=True)

    class Meta:
        model = StaffProfile
        fields = [
            'user_id', 'username', 'telephone', 'commune', 'specialite', 
            'disponibilite', 'created_at', 'updated_at'
        ]


class DeviceTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceToken
        fields = ['id', 'token', 'platform', 'created_at']
        read_only_fields = ['id', 'created_at']
