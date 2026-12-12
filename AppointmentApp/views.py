from django.http import Http404
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, DetailView, CreateView

from AccountApp.models import Patient
from .forms import AppointmentForm
from .models import Appointment


# =====================================================================
# Partie IV - Function-Based Views
# =====================================================================

# Correspondance entre le morceau d'URL capturé par re_path et le statut
STATUS_SLUGS = {
    "en-attente": Appointment.Status.PENDING,
    "confirme": Appointment.Status.CONFIRMED,
    "annule": Appointment.Status.CANCELLED,
}


# IV.5 - Liste des rendez-vous selon le statut (route déclarée avec re_path)
def ListRdvParStatut(request, status):
    # status arrive sous forme de chaîne : "en-attente", "confirme" ou "annule"
    code = STATUS_SLUGS[status]
    rdvs = (
        Appointment.objects.filter(status=code)
        .select_related("doctor", "patient")
        .order_by("appointment_date")
    )
    context = {
        "rdvs": rdvs,
        "status_label": Appointment.Status(code).label,
        "status_slugs": STATUS_SLUGS.keys(),
    }
    return render(request, "AppointmentApp/rdv_par_statut.html", context)


# IV.7 - Détail d'un rendez-vous d'un patient
def DetailRdv(request, patient_id, rdv_id):
    try:
        rdv = Appointment.objects.select_related("doctor", "patient").get(pk=rdv_id)
    except Appointment.DoesNotExist:
        raise Http404("Ce rendez-vous n'existe pas.")
    if rdv.patient_id != patient_id:
        raise Http404("Ce rendez-vous n'appartient pas à ce patient.")
    return render(request, "AppointmentApp/detail_rdv.html", {"rdv": rdv})


# =====================================================================
# Partie V - Vues génériques (CRUD AppointmentApp)
# =====================================================================

# V.13 - Liste des rendez-vous
# gabarit par défaut : AppointmentApp/appointment_list.html
class ListRdv(ListView):
    model = Appointment
    context_object_name = "rdvs"

    def get_queryset(self):
        return Appointment.objects.select_related("doctor", "patient")


# V.14 - Détail d'un rendez-vous (route detail/<int:pk>/)
# gabarit par défaut : AppointmentApp/appointment_detail.html
class DetailRdvView(DetailView):
    model = Appointment
    context_object_name = "rdv"


# V.15 - Prendre un rendez-vous pour le patient de l'URL
class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentForm          # doctor, appointment_date, reason
    template_name = "AppointmentApp/prendre_rdv.html"

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs["patient_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context

    def form_valid(self, form):
        form.instance.patient = self.patient                   # patient de l'URL
        form.instance.status = Appointment.Status.PENDING      # « En attente »
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.patient.pk])
