from django.contrib import admin
from .models import WorkType


@admin.register(WorkType)
class WorkTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'base_price', 'base_percent', 'active')
    list_filter = ('active',)
    search_fields = ('name',)
