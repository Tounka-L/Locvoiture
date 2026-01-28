from django.urls import path
from django.contrib import admin
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # --- ESPACE PUBLIC ---
    path('admin/statistiques/', views.admin_stats_view, name='admin_stats'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    path('', views.VehiculeListView.as_view(), name='home'),  
    path('vehicule/<int:pk>/', views.VehiculeDetailView.as_view(), name='vehicule_detail'),  
    
    # --- AUTHENTIFICATION (Django Built-in) ---
    path('inscription/', views.register, name='register'),  
    path('connexion/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='logout'),
    
    # --- ESPACE CLIENT (Authentifié) ---
    path('profil/modifier/', views.update_profile, name='update_profile'),
    path('reservation/creer/', views.ReservationCreateView.as_view(), name='reservation_creer'), 
    path('client/dashboard/', views.ClientDashboardView.as_view(), name='dashboard'),  
    path('reservation/<int:res_id>/contrat/', views.generate_pdf_contract, name='telecharger_contrat'),  
    
    # --- ADMINISTRATION & STATS --- 
      
]