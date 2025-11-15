from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserProfile


User = get_user_model()

# Signals are no longer needed since UserProfile is the custom user model (inherits from AbstractUser)
# The UserProfile IS the user, so no separate profile creation is required
