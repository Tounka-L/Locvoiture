from django.contrib import admin
from django.utils.html import format_html
from .models import Vehicule, Reservation, Profile

@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    # Colonnes affichées dans la liste
    list_display = ('aperçu_image', 'marque', 'modele', 'categorie', 'prix_journalier', 'disponibilité')
    list_filter = ('categorie', 'est_disponible')
    search_fields = ('marque', 'modele')
    
    # Méthodes pour rendre l'interface plus jolie
    def aperçu_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 35px; border-radius: 5px; object-fit: cover;" />', obj.image.url)
        return "Pas d'image"

    def disponibilité(self, obj):
        color = "green" if obj.est_disponible else "red"
        icon = "check-circle" if obj.est_disponible else "x-circle"
        return format_html('<b style="color: {};"><i class="bi bi-{}"></i> {}</b>', 
                           color, icon, "Disponible" if obj.est_disponible else "Loué")

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    # Ajoutez 'statut' explicitement ici pour que list_editable fonctionne
    list_display = ('id', 'client', 'vehicule', 'date_debut', 'statut', 'statut_badge', 'prix_total')
    
    # Maintenant 'statut' peut être édité car il est dans list_display
    list_editable = ('statut',) 
    
    list_filter = ('statut', 'date_debut')
    search_fields = ('client__username', 'vehicule__modele')

    def statut_badge(self, obj):
        colors = {
            'EN_ATTENTE': '#ffc107',
            'CONFIRMEE': '#198754',
            'TERMINEE': '#0dcaf0',
            'ANNULEE': '#dc3545',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 10px; border-radius: 12px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.statut, '#6c757d'),
            obj.get_statut_display()
        )
    statut_badge.short_description = "Aperçu Visuel"