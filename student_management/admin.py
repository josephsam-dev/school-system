from django.contrib import admin
from .models import School, Class, Student, Attendance, Subject, Result
from .models import Teacher

admin.site.register(School)
admin.site.register(Class)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(Subject)
admin.site.register(Result)
admin.site.register(Teacher)