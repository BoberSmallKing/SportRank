from django.contrib import admin
from .models import Sport, Event, CategoryTemplate, EventCategory

admin.site.register(Sport)
admin.site.register(CategoryTemplate)
admin.site.register(Event)
admin.site.register(EventCategory)