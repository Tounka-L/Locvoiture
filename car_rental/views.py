from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Profile, Vehicule, Reservation
from django.db.models import Q, Sum
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .forms import ReservationForm, ProfileUpdateForm # Pensez à ajouter ProfileUpdateForm dans forms.py
from django.urls import reverse_lazy
import json
from django.http import JsonResponse
from .agents.crew import RentalCrew
from django.views.decorators.csrf import csrf_exempt



# 1. Accueil : Recherche et filtrage
class VehiculeListView(ListView):
    model = Vehicule
    template_name = 'cars/home.html'
    context_object_name = 'vehicules'

    def get_queryset(self):
        queryset = Vehicule.objects.filter(est_disponible=True) 
        query = self.request.GET.get('q')
        categorie = self.request.GET.get('categorie')
        
        if query:
            queryset = queryset.filter(Q(marque__icontains=query) | Q(modele__icontains=query))
        if categorie:
            queryset = queryset.filter(categorie=categorie)
        return queryset

# 2. Fiche Détail
class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = 'cars/vehicule_detail.html'
    context_object_name = 'vehicule'

class ReservationCreateView(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm 
    template_name = 'cars/reservation_form.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        # 1. On lie l'utilisateur connecté
        form.instance.client = self.request.user
        
        # 2. Récupération des données nettoyées
        vehi = form.cleaned_data.get('vehicule')
        debut = form.cleaned_data.get('date_debut')
        fin = form.cleaned_data.get('date_fin')
        
        # 3. Validation logique des dates (Sécurité côté serveur)
        if debut and fin:
            if fin <= debut:
                form.add_error('date_fin', "La date de retour doit être après la date de départ.")
                return self.form_invalid(form)
            
            # Calcul du prix
            duree = (fin - debut).days
            if duree < 1: duree = 1
            form.instance.prix_total = duree * vehi.prix_journalier

        # 4. Vérification sécurisée du profil (évite l'erreur RelatedObjectDoesNotExist)
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        
        if not profile.telephone or not profile.num_permis:
            messages.warning(self.request, "Réservation enregistrée ! N'oubliez pas de compléter votre profil pour le contrat.")
        else:
            messages.success(self.request, "Votre demande de réservation a été envoyée avec succès.")
            
        return super().form_valid(form)

# 4. Dashboard Client
class ClientDashboardView(LoginRequiredMixin, ListView):
    model = Reservation
    template_name = 'client/dashboard.html'
    context_object_name = 'reservations'

    def get_queryset(self):
        return Reservation.objects.filter(client=self.request.user).order_by('-date_creation')

# 5. Mise à jour du Profil (Nouveau !)
@login_required
def update_profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Vos informations ont été mises à jour.")
            return redirect('dashboard')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    return render(request, 'client/update_profile.html', {'form': form})

# 6. Statistiques Admin
@staff_member_required 
def admin_stats_view(request):
    total_ca = Reservation.objects.filter(statut='TERMINEE').aggregate(Sum('prix_total'))
    total_vehicules = Vehicule.objects.count()
    vehicules_loues = Reservation.objects.filter(statut='EN_COURS').count()
    
    context = {
        'total_ca': total_ca['prix_total__sum'] or 0,
        'total_vehicules': total_vehicules,
        'vehicules_loues': vehicules_loues,
        'taux_occupation': (vehicules_loues / total_vehicules * 100) if total_vehicules > 0 else 0
    }
    return render(request, 'admin/stats.html', context) 

# 7. Génération de Contrat PDF
@login_required
def generate_pdf_contract(request, res_id):
    reservation = get_object_or_404(Reservation, id=res_id, client=request.user)
    
    # Sécurité : On ne génère le contrat que si la réservation est confirmée
    if reservation.statut not in ['CONFIRMEE', 'EN_COURS', 'TERMINEE']:
        return HttpResponse("Le contrat n'est pas encore disponible pour cette réservation.", status=403)

    template_path = 'client/contrat_pdf.html'
    context = {'reservation': reservation}
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Contrat_{reservation.id}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('Erreur lors de la création du PDF', status=500)
    return response 

# 8. Inscription
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Compte créé. Bienvenue chez LocVoiture !")
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})







@csrf_exempt
def chatbot_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_query = data.get("message")

            # 1. Récupérer l'historique de la session (vide par défaut)
            chat_history = request.session.get('chat_history', [])

            # 2. Initialiser l'équipage avec l'historique actuel
            crew_instance = RentalCrew(user_query=user_query, chat_history=chat_history)
            ai_response = crew_instance.run()

            # 3. Mettre à jour l'historique avec l'échange actuel
            chat_history.append({"role": "user", "content": user_query})
            chat_history.append({"role": "assistant", "content": ai_response})

            # 4. Sauvegarder dans la session (on garde les 10 derniers messages pour la performance)
            request.session['chat_history'] = chat_history[-10:]
            request.session.modified = True # Crucial pour que Django enregistre

            return JsonResponse({"response": ai_response})

        except Exception as e:
            print(f"Erreur Chatbot: {str(e)}")
            return JsonResponse({"error": "Désolé, je rencontre une difficulté technique."}, status=500)

    return JsonResponse({"error": "Méthode non autorisée"}, status=405)