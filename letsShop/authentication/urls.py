from django.urls import path
from . import views

urlpatterns = [
    # Web views
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('signin/', views.SignInView.as_view(), name='signin'),
    path('signout/', views.SignOutView.as_view(), name='signout'),
    
    # API endpoints
    path('api/signup/', views.api_signup, name='api_signup'),
    path('api/signin/', views.api_signin, name='api_signin'),
    path('api/verify-token/', views.api_verify_token, name='api_verify_token'),
]

