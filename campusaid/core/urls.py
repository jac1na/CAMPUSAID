# core/urls.py

from django.urls import path
from . import views
from django.http import HttpResponse

app_name = 'core'

urlpatterns = [
    # Auth URLs
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Skills
    path('share-skills/', views.share_skills, name='share_skills'),
    path('my-skills/', views.my_skills, name='my_skills'),
    path('skills/<uuid:skill_id>/edit/', views.edit_skill, name='edit_skill'),
    path('skills/<uuid:skill_id>/delete/', views.delete_skill, name='delete_skill'),
    
    # Help Requests
    path('get-assistance/', views.get_assistance, name='get_assistance'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('browse-requests/', views.browse_requests, name='browse_requests'),
    path('request/<uuid:request_id>/', views.help_request_detail, name='help_request_detail'),
    path('request/<uuid:request_id>/accept/', views.accept_help_request, name='accept_request'),
    
    # Help Sessions
    path('help-sessions/', views.my_help_sessions, name='my_help_sessions'),
    path('session/<uuid:session_id>/', views.help_session_detail, name='help_session_detail'),
    path('session/<uuid:session_id>/complete/', views.complete_session, name='complete_session'),
    
    # Reviews
    path('session/<uuid:session_id>/review/', views.add_review, name='add_review'),
    
    # Profile
    path('profile/', views.profile, name='profile'),
    path('profile/<str:username>/', views.profile, name='profile_view'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # Wallet
    path('wallet/', views.wallet, name='wallet'),
    
    # Search
    path('search/', views.search, name='search'),
    path('test/', lambda request: HttpResponse("URL WORKS"))
    
]

