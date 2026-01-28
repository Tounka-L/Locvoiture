# Dans car_rental/agents/tools.py
from crewai.tools import BaseTool # <-- Utilise 'crewai.tools' au lieu de 'crewai_tools'
from car_rental.models import Vehicule

class CarDatabaseTool(BaseTool):
    name: str = "Catalogue_Vehicules"
    description: str = "Recherche les voitures disponibles et leurs tarifs."

    def _run(self, query: str) -> str:
        # On interroge la base de données Django
        voitures = Vehicule.objects.filter(est_disponible=True)
        if not voitures.exists():
            return "Désolé, aucune voiture n'est disponible pour le moment."

        res = "Voici nos voitures disponibles actuellement :\n"
        for v in voitures:
            res += f"- {v.marque} {v.modele} ({v.categorie}) : {v.prix_journalier} FCFA/jour\n"
        return res