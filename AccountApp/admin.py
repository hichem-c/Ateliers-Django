from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import Sum
from django.utils import timezone

from AppointmentApp.admin import AppointmentInline
from AppointmentApp.models import Appointment
from .models import User, Specialty, Doctor, Patient


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations personnelles", {
            "fields": ("first_name", "last_name", "email"),
        }),
    )


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "license_number", "phone",
                    "duree_confirmee_jour")
    list_filter = ("specialties",)
    search_fields = ("license_number", "last_name", "first_name")
    ordering = ("last_name",)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )
    # --- Pour aller plus loin ---
    filter_horizontal = ("specialties",)
    list_per_page = 10

    def get_readonly_fields(self, request, obj=None):
        # license_number n'est plus modifiable après la création
        return ("license_number",) if obj else ()

    @admin.display(description="RDV confirmés aujourd'hui (min)")
    def duree_confirmee_jour(self, obj):
        total = Appointment.objects.filter(
            doctor=obj,
            status=Appointment.Status.CONFIRMED,
            appointment_date__date=timezone.localdate(),
        ).aggregate(total=Sum("duration_minutes"))["total"]
        return total or 0


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id")
    ordering = ("last_name",)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )
    inlines = [AppointmentInline]
    list_per_page = 10

    def get_readonly_fields(self, request, obj=None):
        # national_id n'est plus modifiable après la création
        return ("national_id",) if obj else ()
