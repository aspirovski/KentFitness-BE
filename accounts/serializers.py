from django.core.exceptions import ValidationError as DjangoValidationError
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, MemberProfile


def tokens_for(user):

    refresh = RefreshToken.for_user(user) #Creates refresh token for user
    return {"refresh": str(refresh), "access": str(refresh.access_token)}

class UserSerializer(serializers.ModelSerializer): #serializers.ModelSerializer - based on existing DB model

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "role", "date_joined")
        read_only_fields = ("id", "role", "date_joined")

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True, style = {"input_type": "password"})

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name", "phone", "role")
        extra_kwargs = { #Customize behaviour of individual fields
            "first_name": {"required": True, "allow_blank": False},
            "last_name": {"required": True, "allow_blank": False},
            "phone": {"required": True, "allow_blank": False},
        }

    def validate_email(self, value):

        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():  #Check if user with that email exists
            raise serializers.ValidationError("Email already exists")
        return value

    def validate(self, attrs): #Validate multiple fields together

        candidate = User(
            email = attrs.get("email", ""),
            first_name = attrs.get("first_name", ""),
            last_name = attrs.get("last_name", ""),
        )
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class LoginSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        attrs[self.username_field] = attrs[self.username_field].strip().lower()  #Makes email look like as it should
        data = super().validate(attrs) #Check if email and pass are correct
        data["user"] = UserSerializer(self.user).data  #Receive tokens and user info
        return data

class MemberProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemberProfile
        fields = (
            "height_cm", "weight_kg", "phase", "workout_type",
            "target_protein_g", "target_carbs_g", "target_fat_g", "updated_at",
        )
        read_only_fields = ("updated_at",)