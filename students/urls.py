from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.student_logout, name='student_logout'),
    path('register/', views.student_register, name='student_register'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path("students/", views.students_list, name="students_list"),
    path("students/add/", views.add_student, name="add_student"),
    path("students/edit/<int:student_id>/", views.edit_student, name="edit_student"),
    path("students/delete/<int:student_id>/", views.delete_student, name="delete_student"),

     path("courses/", views.courses_list, name="courses_list"),
    path("courses/add/", views.add_course, name="add_course"),
    path("courses/edit/<int:course_id>/", views.edit_course, name="edit_course"),
    path("courses/delete/<int:course_id>/", views.delete_course, name="delete_course"),


    # Home
    path('', views.home_view, name='home'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Password Reset Flow
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='students/password_reset.html'
    ), name='password_reset'),

    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='students/password_reset_done.html'
    ), name='password_reset_done'),

    # Note: Confirm URL must have uidb64 and token
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='students/password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='students/password_reset_complete.html'
    ), name='password_reset_complete'),
]
