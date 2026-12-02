from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password = None, **extra_fields):

        if not email:
            raise ValueError('Email is required')

        email = self.normalize_email(email) # Makes all characters low
        user = self.model(email = email, **extra_fields) # Creates user object
        user.set_password(password)
        user.save(using = self._db)
        return user

    def create_superuser(self, email, password = None, **extra_fields):

        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):

    class Role(models.TextChoices):
        MEMBER = "member", "Member"
        GYM = "gym", "Gym"
        TRAINER = "trainer", "Trainer"

    username = None
    email = models.EmailField(unique = True)
    phone = models.CharField(max_length = 30, blank = True)
    role = models.CharField(max_length = 10, choices = Role.choices, default = Role.MEMBER)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

class MemberProfile(models.Model):

    class Phase(models.TextChoices):
        CUT = "cut", "Cut"
        BULK = "bulk", "Bulk"
        MAINTAIN = "maintain", "Maintain"

    class WorkoutType(models.TextChoices):
        BODYBUILDING = "bodybuilding", "Bodybuilding"
        STREET_WORKOUT = "street_workout", "Street Workout"
        MEDITATION = "meditation", "Meditation"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='member_profile')

    height_cm = models.PositiveSmallIntegerField(
        null = True, blank = True, validators=[MinValueValidator(50), MaxValueValidator(250)]
    )
    weight_kg = models.DecimalField(
        max_digits = 5, decimal_places = 1, null = True, blank = True,
        validators=[MinValueValidator(30), MaxValueValidator(400)]
    )
    phase = models.CharField(max_length=10, choices=Phase.choices, blank=True)
    workout_type = models.CharField(max_length=20, choices=WorkoutType.choices, blank=True)
    
    target_protein_g = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(1000)])
    target_carbs_g = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(2000)])
    target_fat_g = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(1000)])
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.email}"
