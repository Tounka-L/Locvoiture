from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20, null=True, blank=True) 
    num_permis = models.CharField(max_length=50, null=True, blank=True) 

    def __str__(self):
        return f"Profil de {self.user.username}"

# --- Signaux pour créer le profil automatiquement ---
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

class Vehicule(models.Model):
    CATEGORIES = [
        ('CITADINE', 'Citadine'), ('BERLINE', 'Berline'),
        ('SUV', 'SUV'), ('UTILITAIRE', 'Utilitaire'), ('PRESTIGE', 'Prestige')
    ] 
    
    immatriculation = models.CharField(max_length=20, unique=True)
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    categorie = models.CharField(max_length=20, choices=CATEGORIES) 
    carburant = models.CharField(max_length=20) 
    boite_vitesse = models.CharField(max_length=20) 
    nb_places = models.IntegerField() 
    prix_journalier = models.DecimalField(max_digits=10, decimal_places=2) 
    image = models.ImageField(upload_to='vehicules/') 
    est_disponible = models.BooleanField(default=True) 

    def __str__(self):
        return f"{self.marque} {self.modele}"

class Reservation(models.Model):
    STATUTS = [
        ('ATTENTE', 'En attente'), ('CONFIRMEE', 'Confirmée'),
        ('EN_COURS', 'En cours'), ('TERMINEE', 'Terminée'), ('ANNULEE', 'Annulée')
    ] 
    
    client = models.ForeignKey(User, on_delete=models.CASCADE) 
    vehicule = models.ForeignKey(Vehicule, on_delete=models.CASCADE)
    date_debut = models.DateTimeField() 
    date_fin = models.DateTimeField() 
    prix_total = models.DecimalField(max_digits=10, decimal_places=2, editable=False) 
    statut = models.CharField(max_length=20, choices=STATUTS, default='ATTENTE') 
    date_creation = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Calcul : si la différence est < 1 jour, on compte 1 jour
        delta = self.date_fin - self.date_debut
        jours = delta.days
        if delta.total_seconds() > 0 and jours == 0:
            jours = 1
        elif jours < 0:
            jours = 0 # Sécurité contre les dates inversées
            
        self.prix_total = jours * self.vehicule.prix_journalier
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Réservation #{self.id} - {self.vehicule}"