from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import ListView, UpdateView, DeleteView

from AppointmentApp.forms import AppointmentUpdateForm
from AppointmentApp.models import Appointment
from .models import Doctor, Patient


def home(request):
    return render(request, "AccountApp/home.html")


# =====================================================================
# Partie IV - Function-Based Views
# =====================================================================

# IV.2 - HttpResponse simple avec un paramètre <str:classe>
def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


# IV.3 - Liste des médecins (version fonction), triée par username
def ListMedecin(request):
    doctors = Doctor.objects.prefetch_related("specialties").order_by("username")
    context = {"doctors": doctors}
    return render(request, "AccountApp/list_medecin.html", context)


# IV.4 - Détail d'un médecin : spécialités, rendez-vous et patients (404 sinon)
def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    appointments = (
        Appointment.objects.filter(doctor=doctor)
        .select_related("patient")
        .order_by("appointment_date")
    )
    patients = Patient.objects.filter(appointment__doctor=doctor).distinct()
    context = {
        "doctor": doctor,
        "appointments": appointments,
        "patients": patients,
    }
    return render(request, "AccountApp/detail_medecin.html", context)


# =====================================================================
# Partie V - Vues génériques (CRUD AccountApp selon la liste des RDV)
# =====================================================================

# V.8 - ListMedecin réécrite avec ListView (réutilise le gabarit de la partie IV)
class ListMedecinView(ListView):
    model = Doctor
    template_name = "AccountApp/list_medecin.html"
    context_object_name = "doctors"

    def get_queryset(self):
        return Doctor.objects.prefetch_related("specialties").order_by("username")


# V.9 - Liste des patients, avec un lien « Mes rendez-vous »
class ListPatient(ListView):
    model = Patient
    template_name = "AccountApp/list_patient.html"
    context_object_name = "patients"
    ordering = ["last_name", "first_name"]


# V.9.2 - Rendez-vous d'un patient (404 si le patient n'existe pas)
def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor")
        .order_by("appointment_date")
    )
    return render(request, "AccountApp/mes_rdv.html",
                  {"patient": patient, "rdvs": rdvs})


class PatientRdvMixin:
    """Limite les rendez-vous à ceux du patient de l'URL."""

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs["patient_id"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = get_object_or_404(Patient, pk=self.kwargs["patient_id"])
        return context


# V.10 - Modifier un RDV (date, motif) uniquement s'il est « En attente »
class UpdateRdv(PatientRdvMixin, UpdateView):
    model = Appointment
    form_class = AppointmentUpdateForm
    template_name = "AccountApp/update_rdv.html"
    context_object_name = "rdv"

    def get_queryset(self):
        # queryset = Appointment.objects.filter(status=...)
        return super().get_queryset().filter(status=Appointment.Status.PENDING)

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.kwargs["patient_id"]])


# V.11 - Annuler un RDV (POST uniquement, avec {% csrf_token %})
@require_POST
def AnnulerRdv(request, patient_id, pk):
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    rdv.status = Appointment.Status.CANCELLED
    rdv.save(update_fields=["status", "updated_at"])
    return redirect("mes_rdv", patient_id=patient_id)


# V.12 - Supprimer un RDV (page de confirmation, puis retour à la liste des patients)
class DeleteRdv(PatientRdvMixin, DeleteView):
    model = Appointment
    template_name = "AccountApp/delete_rdv.html"
    context_object_name = "rdv"
    success_url = reverse_lazy("list_patient")
