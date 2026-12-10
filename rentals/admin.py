# Register your models here.

from django.contrib import admin
from .models import Building, TenantReview, BuildingQuestion, BuildingAnswer

admin.site.register(Building)
admin.site.register(TenantReview)
admin.site.register(BuildingQuestion)
admin.site.register(BuildingAnswer)
