from django.contrib import admin
from .models import EmailConfirmationCode, AthleteProfile, CoachProfile, OrganizerProfile, City, Region, User

admin.site.register(EmailConfirmationCode)
admin.site.register(AthleteProfile)
admin.site.register(CoachProfile)
admin.site.register(OrganizerProfile)
admin.site.register(City)
admin.site.register(Region)
admin.site.register(User)