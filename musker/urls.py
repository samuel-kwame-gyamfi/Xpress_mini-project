from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name="home"),
    path('profile_list/', views.profile_list, name='profile_list'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('followers/<str:username>/', views.followers, name='followers'),
    path('follows/<str:username>/', views.follows, name='follows'),
    path('follow/<str:username>/', views.follow, name='follow'),
    path('unfollow/<str:username>/', views.unfollow, name='unfollow'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('update_user/', views.update_user, name='update_user'),
    path('meep_like/<int:pk>/', views.meep_like, name="meep_like"),
    path('comment_like/<int:pk>/', views.comment_like, name="comment_like"),
    path('share_meep/<int:pk>/', views.share_meep, name="share_meep"),
    path('meep_show/<int:pk>/', views.meep_show, name="meep_show"),
    path('delete_meep/<int:pk>/', views.delete_meep, name="delete_meep"),
    path('edit_meep/<int:pk>/', views.edit_meep, name="edit_meep"),
    path('search/', views.search, name='search'),
    path('hashtag/<str:tag>/', views.hashtag_feed, name='hashtag_feed'),
    
    # Analytics URLs
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    path('analytics/post/<int:pk>/', views.content_analytics, name='content_analytics'),
    
    # Gamification URLs
    path('gamification/', views.gamification_dashboard, name='gamification_dashboard'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    
    # Remove this line: path('profile/pk/<int:pk>/', views.profile_by_pk, name='profile_by_pk'),
    
    # Password Reset URLs
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='password/password_reset.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password/password_reset_complete.html'), name='password_reset_complete'),
]