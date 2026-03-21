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

urlpatterns = [


path('admin/', admin.site.urls),

path('attendance/', take_attendance, name='take_attendance'),

path('check-result/', check_result, name='check_result'),

path('school/login/', views.school_login, name='school_login'),

path('school/dashboard/', views.school_dashboard, name='school_dashboard'),

path('download-result/<int:student_id>/', download_result_pdf, name='download_result'),

path('upload-result/', upload_result, name='upload_result'),

path('teacher-login/', teacher_login, name='teacher_login'),

path('teacher-dashboard/', teacher_dashboard, name='teacher_dashboard'),

path('teacher-logout/', teacher_logout, name='teacher_logout'),

path('teacher-students/', teacher_students, name='teacher_students'),

path('student-result/<str:student_id>/', student_result, name='student_result'),

path('add-comment/<int:student_id>/', views.add_comment, name='add_comment'),

# path("<slug:school_slug>/check-result/", views.check_result, name="school_check_result"),

path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

path('add-student/', views.add_student, name='add_student'),

path('add-teacher/', views.add_teacher, name='add_teacher'),

path("teacher-results/", views.teacher_results, name="teacher_results"),

path("edit-result/<int:id>/", views.edit_result, name="edit_result"),

path('', views.home, name='home'),

 path('attendance-history/', views.attendance_history, name='attendance_history'),

 path('admin-students/', views.admin_students, name='admin_students'),

 path('edit-student/<int:id>/', views.edit_student, name='edit_student'),

path('delete-student/<int:id>/', views.delete_student, name='delete_student'),

path('register-school/', views.register_school, name='register_school'),

path('approve-schools/', views.approve_school, name='approve_schools'),

path('approve-school/<int:school_id>/', views.approve_school, name='approve_school'),

path('assign-class/', views.assign_class, name='assign_class'),

path('school/logout/', views.school_logout, name='school_logout'),

]
