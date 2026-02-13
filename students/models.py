from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


# ------------------------
# Custom User Model
# ------------------------
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return self.username


# ------------------------
# Course Model
# ------------------------
class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ------------------------
# Student Profile Model (FIXED)
# ------------------------
class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, null=True, blank=True)
    roll_number = models.CharField(max_length=20, unique=True, null=True, blank=True)

    # FIX: CharField → ForeignKey
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)

    year_of_admission = models.IntegerField(null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    image = models.ImageField(upload_to='profile_pic/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.roll_number}"


# ------------------------
# Auto Create Profile
# ------------------------
@receiver(post_save, sender=CustomUser)
def create_student_profile(sender, instance, created, **kwargs):
    if created and instance.role == "student":
        StudentProfile.objects.get_or_create(
            user=instance,
            defaults={"name": instance.username}
        )
