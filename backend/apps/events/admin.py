from django.contrib import admin
from .models import Sport, Event, CategoryTemplate, EventCategory, Application, ApplicationEntry

admin.site.register(Sport)
admin.site.register(CategoryTemplate)
admin.site.register(Event)
admin.site.register(EventCategory)
admin.site.register(Application)
admin.site.register(ApplicationEntry)