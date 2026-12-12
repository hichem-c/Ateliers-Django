from django import forms

from .models import Appointment


class DateTimeLocalInput(forms.DateTimeInput):
    """Champ date + heure natif du navigateur (<input type="datetime-local">)."""
    input_type = "datetime-local"

    def __init__(self, **kwargs):
        kwargs.setdefault("format", "%Y-%m-%dT%H:%M")
        super().__init__(**kwargs)


class AppointmentForm(forms.ModelForm):
    """Formulaire de prise de rendez-vous (PrendreRdv) : le patient vient de l'URL."""

    class Meta:
        model = Appointment
        fields = ["doctor", "appointment_date", "reason"]
        widgets = {
            "appointment_date": DateTimeLocalInput(),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "doctor": "Médecin",
            "appointment_date": "Date et heure",
            "reason": "Motif",
        }


class AppointmentUpdateForm(forms.ModelForm):
    """Formulaire de modification (UpdateRdv) : seulement la date et le motif.
    Le statut n'y figure pas : le patient ne peut pas le modifier."""

    class Meta:
        model = Appointment
        fields = ["appointment_date", "reason"]
        widgets = {
            "appointment_date": DateTimeLocalInput(),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "appointment_date": "Date et heure",
            "reason": "Motif",
        }

    def clean(self):
        cleaned = super().clean()
        date = cleaned.get("appointment_date")
        # "doctor" ne fait pas partie du formulaire : Django ne vérifie donc pas
        # la UniqueConstraint (doctor, appointment_date). On la vérifie ici.
        if date and Appointment.objects.filter(
            doctor=self.instance.doctor, appointment_date=date
        ).exclude(pk=self.instance.pk).exists():
            self.add_error(
                "appointment_date",
                "Ce médecin a déjà un rendez-vous à cette date.",
            )
        return cleaned
