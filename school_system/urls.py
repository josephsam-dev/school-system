from student_management.views import add_class
from django.contrib import admin
from django.urls import path, include
from student_management import views
from student_management.views import take_attendance, check_result
from student_management.views import school_dashboard
from student_management.views import download_result_pdf
from student_management.views import upload_result, student_result
from student_management.views import teacher_login, teacher_dashboard
from student_management.views import teacher_logout
from student_management.views import teacher_students
from student_management.views import teacher_upload_results
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    path('admin/', admin.site.urls),

    path('attendance/', take_attendance, name='take_attendance'),

    path('check-result/', check_result, name='check_result'),

    path('school/login/', views.school_login, name='school_login'),

    path('school/dashboard/', views.school_dashboard, name='school_dashboard'),

    path(
        'download-result/<str:student_id>/',
        download_result_pdf,
        name='download_result'
    ),

    path('upload-result/', upload_result, name='upload_result'),

    path('teacher-login/', teacher_login, name='teacher_login'),

    path(
        'teacher-dashboard/',
        teacher_dashboard,
        name='teacher_dashboard'
    ),

    path(
        'teacher-upload-results/',
        teacher_upload_results,
        name='teacher_upload_results'
    ),

    path('teacher-logout/', teacher_logout, name='teacher_logout'),

    path('teacher-students/', teacher_students, name='teacher_students'),

    path(
        'student-result/<str:student_id>/',
        student_result,
        name='student_result'
    ),

    path(
        'add-comment/<int:student_id>/',
        views.add_comment,
        name='add_comment'
    ),

    # path("<slug:school_slug>/check-result/", views.check_result, name="school_check_result"),

    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path('add-student/', views.add_student, name='add_student'),

    path('add-teacher/', views.add_teacher, name='add_teacher'),

    path(
        "teacher-results/",
        views.teacher_results,
        name="teacher_results"
    ),

    path(
        "edit-result/<int:id>/",
        views.edit_result,
        name="edit_result"
    ),

    path('', views.home, name='home'),

    path(
        'attendance-history/',
        views.attendance_history,
        name='attendance_history'
    ),

    path(
        'admin-students/',
        views.admin_students,
        name='admin_students'
    ),

    path(
        'edit-student/<int:id>/',
        views.edit_student,
        name='edit_student'
    ),

    path(
        'delete-student/<int:id>/',
        views.delete_student,
        name='delete_student'
    ),

    path(
        'register-school/',
        views.register_school,
        name='register_school'
    ),

    path(
        'approve-schools/',
        views.approve_school,
        name='approve_schools'
    ),

    path(
        'approve-school/<int:school_id>/',
        views.approve_school,
        name='approve_school'
    ),

    path(
        'assign-class/',
        views.assign_class,
        name='assign_class'
    ),

    path(
        'school/logout/',
        views.school_logout,
        name='school_logout'
    ),

    path(
        'school-login/',
        views.school_login,
        name='school_login'
    ),

    path('chaining/', include('smart_selects.urls')),

    path('add-class/', add_class, name='add_class'),

    path('classes/', views.view_classes, name='view_classes'),

    path(
        'assign-teacher/',
        views.assign_teacher,
        name='assign_teacher'
    ),

    path('teachers/', views.view_teachers, name='view_teachers'),

    path(
        'edit-teacher/<int:teacher_id>/',
        views.edit_teacher,
        name='edit_teacher'
    ),

    path(
        'delete-teacher/<int:teacher_id>/',
        views.delete_teacher,
        name='delete_teacher'
    ),

    path(
        'class/<int:class_id>/students/',
        views.class_students,
        name='class_students'
    ),

    path('add-subject/', views.add_subject, name='add_subject'),

    path('subjects/', views.view_subjects, name='view_subjects'),

    path(
        'load-subjects/',
        views.load_default_subjects,
        name='load_default_subjects'
    ),

    path(
        'get-subjects/',
        views.get_subjects,
        name='get_subjects'
    ),

    path(
        'bulk-upload-results/',
        views.bulk_upload_results,
        name='bulk_upload_results'
    ),

    path(
        'bulk-upload-students/',
        views.bulk_upload_students,
        name='bulk_upload_students'
    ),

   path(
    'bulk-upload-results-excel/',
    views.bulk_upload_results_excel,
    name='bulk_upload_results_excel'
),

path(
    "teacher-clock-in/",
    views.teacher_clock_in,
    name="teacher_clock_in"
),

path(
    "teacher-attendance-records/",
    views.teacher_attendance_records,
    name="teacher_attendance_records"
),

]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)