# GestionCabinetMedical — Étude de cas CRUD (Django 5.2)

Applications : `AccountApp` (User, Doctor, Patient, Specialty) et `AppointmentApp` (Appointment).

## Lancer le projet
```bash
python -m venv env
env\Scripts\activate          # Windows  (Linux/Mac : source env/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Back-Office : http://127.0.0.1:8000/admin/

## Routes Front-Office
| URL | Vue | Partie |
|---|---|---|
| `/` | home | — |
| `/bonjour/<classe>/` | bonjour (HttpResponse) | IV.2 |
| `/medecins/fbv/` | ListMedecin (fonction) | IV.3 |
| `/medecins/<id>/` | DetailMedecin | IV.4 |
| `/rdv/rendez-vous/<en-attente\|confirme\|annule>/` | ListRdvParStatut (re_path) | IV.5 |
| `/rdv/<patient_id>/<rdv_id>/` | DetailRdv | IV.7 |
| `/medecins/` | ListMedecinView (ListView) | V.8 |
| `/patients/` | ListPatient (ListView) | V.9 |
| `/patients/<patient_id>/rdv/` | MesRdv | V.9.2 |
| `/patients/<patient_id>/rdv/<pk>/modifier/` | UpdateRdv (UpdateView) | V.10 |
| `/patients/<patient_id>/rdv/<pk>/annuler/` | AnnulerRdv (POST) | V.11 |
| `/patients/<patient_id>/rdv/<pk>/supprimer/` | DeleteRdv (DeleteView) | V.12 |
| `/rdv/` | ListRdv (ListView) | V.13 |
| `/rdv/detail/<pk>/` | DetailRdvView (DetailView) | V.14 |
| `/rdv/<patient_id>/nouveau/` | PrendreRdv (CreateView) | V.15 |
