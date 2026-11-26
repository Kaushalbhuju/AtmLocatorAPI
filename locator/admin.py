from django.contrib import admin

from .models import ATM


@admin.register(ATM)
class ATMAdmin(admin.ModelAdmin):
    list_display = (
        "bank_name",
        "location",
        "is_functional",
        "has_cash",
        "added_on",
    )
    list_filter = ("is_functional", "has_cash", "added_on")
    search_fields = ("bank_name", "location")
    ordering = ("bank_name", "location")
    list_per_page = 25
