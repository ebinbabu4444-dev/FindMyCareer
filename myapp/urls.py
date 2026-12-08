from django.contrib import admin
from django.urls import path
from myapp import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    
    path('', RedirectView.as_view(url='/login/', permanent=False)),
    # HTML Pages
    path('login/', views.login_page, name='login_page'),
    path('register/', views.register_page, name='register_page'),
    path('quiz/', views.quiz_view, name='quiz'),
    path('dashboard/', views.dashboard_view, name='dashboard'), # <--- ADDED DASHBOARD
    path('api/send-roadmap-email/', views.send_roadmap_email, name='send_roadmap_email'),
    
    # API Routes
    path('api/register/', views.register_user, name='api_register'),
    path('api/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/questions/', views.get_questions, name='api_questions'),
    path('api/submit-quiz/', views.submit_quiz, name='api_submit_quiz'),


    path('api/forgot-password/', views.forgot_password),
    path('api/verify-otp/',      views.verify_otp),
    path('api/reset-password/',  views.reset_password),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)