# leaves/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'leaves'

urlpatterns = [
    path('', views.home, name='home'),

    # auth
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='leaves/login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # leave CRUD
    path('leaves/', views.LeaveListView.as_view(), name='leave-list'),
    path('leaves/create/', views.LeaveCreateView.as_view(), name='leave-create'),
    path('leaves/<int:pk>/', views.LeaveDetailView.as_view(), name='leave-detail'),
    path('leaves/<int:pk>/edit/', views.LeaveUpdateView.as_view(), name='leave-edit'),
    path('leaves/<int:pk>/delete/', views.LeaveDeleteView.as_view(), name='leave-delete'),

    # staff status update (approve/reject)
    path('leaves/<int:pk>/status/', views.LeaveStatusUpdateView.as_view(), name='leave-status'),
]
