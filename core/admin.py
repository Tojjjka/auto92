from django.contrib import admin
from .models import Client, Car, Employee


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'phone')
    search_fields = ('last_name', 'first_name', 'phone')
    ordering = ('last_name',)
    # Автозаполнение для связанных моделей, если понадобится
    autocomplete_fields = ()

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'phone')
    search_fields = ('last_name', 'first_name', 'phone')
    ordering = ('last_name',)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model', 'license_plate', 'owner')
    search_fields = ('brand', 'model', 'license_plate', 'vin', 'owner__first_name', 'owner__last_name')
    list_filter = ('brand',)
    autocomplete_fields = ('owner',)

