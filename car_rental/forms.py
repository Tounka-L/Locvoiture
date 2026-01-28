from django import forms
from .models import Reservation, Profile
from django.utils import timezone

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['vehicule', 'date_debut', 'date_fin']
        widgets = {
            'vehicule': forms.Select(attrs={'class': 'form-select'}),
            'date_debut': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'}
            ),
            'date_fin': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'}
            ),
        }

    def clean_date_debut(self):
        date_debut = self.cleaned_data.get('date_debut')
        if date_debut and date_debut < timezone.now():
            raise forms.ValidationError("La date de début ne peut pas être dans le passé.")
        return date_debut

    def clean(self):
        cleaned_data = super().clean()
        date_debut = cleaned_data.get("date_debut")
        date_fin = cleaned_data.get("date_fin")
        vehicule = cleaned_data.get("vehicule")

        # 1. Validation de l'ordre des dates
        if date_debut and date_fin and date_fin <= date_debut:
            raise forms.ValidationError("La date de retour doit être postérieure à la date de départ.")
        
        # 2. Validation de la durée minimale (1 heure)
        if date_debut and date_fin:
            diff = date_fin - date_debut
            if diff.total_seconds() < 3600:
                raise forms.ValidationError("La durée de location minimale est d'une heure.")
        
        # 3. Vérification de la disponibilité (Optionnel mais sécurisant)
        if vehicule and date_debut and date_fin:
            chevauchement = Reservation.objects.filter(
                vehicule=vehicule,
                date_debut__lt=date_fin,
                date_fin__gt=date_debut
            ).exclude(statut='ANNULEE').exists()
            
            if chevauchement:
                raise forms.ValidationError("Ce véhicule est déjà réservé pour ces dates.")
                
        return cleaned_data

# Nouveau formulaire pour compléter le profil client
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['telephone', 'num_permis']
        labels = {
            'telephone': 'Numéro de Téléphone',
            'num_permis': 'Numéro de Permis de Conduire'
        }
        widgets = {
            'telephone': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ex: +223 70 00 00 00'
            }),
            'num_permis': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ex: ABC-12345'
            }),
        }