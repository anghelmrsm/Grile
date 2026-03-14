from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Learning modules
    path('module/', views.subject_list, name='subject_list'),
    path('module/<str:subject_slug>/capitol/<int:topic_id>/', views.topic_questions, name='topic_questions'),

    # Archive
    path('arhiva/', views.archive_list, name='archive_list'),
    path('arhiva/<int:exam_id>/start/', views.archive_exam_start, name='archive_exam_start'),

    # Test generator
    path('generare/', views.generate_test, name='generate_test'),

    # Test
    path('test/<int:test_id>/', views.test_take, name='test_take'),
    path('test/<int:attempt_id>/rezultate/', views.test_results, name='test_results'),

    # Resources
    path('biblioteca/', views.resource_library, name='resource_library'),
]
