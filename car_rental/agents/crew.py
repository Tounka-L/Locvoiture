import os
from crewai import Agent, Task, Crew, Process
from .tools import CarDatabaseTool
from dotenv import load_dotenv

load_dotenv()

class RentalCrew:
    def __init__(self, user_query, chat_history=None):
        self.user_query = user_query
        self.chat_history = chat_history or []
        
        # 1. On injecte la clé Groq directement dans l'environnement
        # CrewAI va la chercher tout seul sous ce nom exact
        self.api_key = os.getenv("GROQ_API_KEY")
        os.environ["GROQ_API_KEY"] = self.api_key
        
        # 2. On définit le modèle via une simple chaîne de caractères
        # Le préfixe "groq/" dit à CrewAI d'utiliser Groq et non OpenAI
        self.model_name = "groq/llama-3.3-70b-versatile"

    def run(self):
        # Formatage de l'historique
        h_str = "\n".join([f"{m['role']}: {m['content']}" for m in self.chat_history])
        
        # On définit l'agent avec le nom du modèle en texte
        conseiller = Agent(
            role="Conseiller LocVoiture",
            goal=f"Aider le client. Contexte: {h_str} | Question: {{query}}",
            backstory="Tu es un expert en location automobile. Tu parles français.",
            llm=self.model_name,  # <--- On passe la string "groq/..."
            tools=[CarDatabaseTool()],
            verbose=True,
            allow_delegation=False
        )

        recommandation_task = Task(
            description="Répondre à : '{query}'",
            expected_output="Une réponse claire en français.",
            agent=conseiller
        )

        # Crew ultra-basique
        my_crew = Crew(
            agents=[conseiller], 
            tasks=[recommandation_task],
            verbose=True,
            process=Process.sequential
        )
        
        # On lance avec les inputs
        result = my_crew.kickoff(inputs={'query': self.user_query})
        return str(result)