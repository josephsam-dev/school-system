"""
URL configuration for school_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from student_management import views
from student_management.views import take_attendance, check_result
from student_management.views import school_dashboard
from student_management.views import download_result_pdf
from student_management.views import upload_result, student_result
from student_management.views import teacher_login, teacher_dashboard
from student_management.views import teacher_logout
from student_management.views import teacher_students
path('student-result/<int:student_id>/', student_result, name='student_result'),

urlpatterns = [

    path('admin/', admin.site.urls),

    path('attendance/', take_attendance, name='attendance'),

    path('check-result/', check_result, name='check_result'),

    path('dashboard/<int:school_id>/', school_dashboard, name='dashboard'),

    path('download-result/<int:student_id>/', download_result_pdf, name='download_result'),

    path('upload-result/', upload_result, name='upload_result'),

    path('teacher-login/', teacher_login, name='teacher_login'),

    path('teacher-dashboard/', teacher_dashboard, name='teacher_dashboard'),

    path('teacher-logout/', teacher_logout, name='teacher_logout'),

    path('teacher-students/', teacher_students, name='teacher_students'),

    path('student-result/<int:student_id>/', student_result, name='student_result'),

    path('add-comment/<int:student_id>/', views.add_comment, name='add_comment'),

    path("<slug:school_slug>/check-result/", views.check_result, name="school_check_result"),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('add-student/', views.add_student, name='add_student'),

    path('add-teacher/', views.add_teacher, name='add_teacher'),

    path("teacher-results/", views.teacher_results, name="teacher_results"),

    path("edit-result/<int:id>/", views.edit_result, name="edit_result"),

    path('', views.home, name='home'),

]