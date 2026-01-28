# 🚗 LocVoiture AI - Assistant de Location Intelligent

LocVoiture AI est une application web de location de voitures intégrant un agent conversationnel intelligent. Le chatbot utilise **CrewAI** et le modèle **Llama 3.3 (via Groq)** pour répondre aux clients, consulter la base de données des véhicules et mémoriser le contexte de la conversation.

## 🌟 Fonctionnalités

- **Agent IA Expert** : Un agent configuré avec CrewAI pour conseiller les clients.
- **Recherche en temps réel** : Intégration d'un outil (`CarDatabaseTool`) pour consulter la flotte de véhicules.
- **Mémoire de session** : Le chatbot se souvient des messages précédents grâce à la gestion des sessions Django.
- **Performance** : Réponses ultra-rapides grâce à l'infrastructure de Groq.
- **Interface Moderne** : Interface de chat intégrée dans une application Django.

## 🛠️ Technologies utilisées

* [Django](https://www.djangoproject.com/) - Framework web Python.
* [CrewAI](https://www.crewai.com/) - Framework pour orchestrer des agents IA.
* [Groq API](https://groq.com/) - Inférence haute performance pour LLM (Llama 3.3-70B).
* [LangChain](https://www.langchain.com/) - Pour la communication avec les modèles de langage.

## 🚀 Installation

### 1. Cloner le dépôt
```bash
git clone [https://github.com/Tounka-L/Locvoiture.git](https://github.com/Tounka-L/Locvoiture.git)
cd  Locvoiture
