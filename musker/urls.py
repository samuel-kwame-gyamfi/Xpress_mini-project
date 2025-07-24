from django.urls import path
from . import views

urlpatterns = [
    # Core Routes
    path('', views.home, name="home"),
    
    # Auth Routes
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('update_user/', views.update_user, name='update_user'),
    
    # Profile Routes
    path('profile_list/', views.profile_list, name='profile_list'),
    path('profile/<str:username>/', views.profile, name='profile'),  # Updated to use username
    path('profile/pk/<int:pk>/', views.profile_by_pk, name='profile_by_pk'),  # Alternative pk-based route
    path('profile/followers/<int:pk>/', views.followers, name='followers'),
    path('profile/follows/<int:pk>/', views.follows, name='follows'),
    path('follow/<int:pk>/', views.follow, name="follow"),
    path('unfollow/<int:pk>/', views.unfollow, name="unfollow"),
    
    # Meep (Post) Routes
    path('meep_like/<int:pk>/', views.meep_like, name="meep_like"),
    path('meep_show/<int:pk>/', views.meep_show, name="meep_show"),
    path('delete_meep/<int:pk>/', views.delete_meep, name="delete_meep"),
    path('edit_meep/<int:pk>/', views.edit_meep, name="edit_meep"),
    
    # Search
    path('search/', views.search, name='search'),
]