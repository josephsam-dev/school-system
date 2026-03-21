from django.contrib import admin
from .models import School, Class, Student, Attendance, Subject, Result, Teacher


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'status')
    list_filter = ('status',)
    search_fields = ('name', 'email')

    actions = ['approve_schools', 'reject_schools']

    def approve_schools(self, request, queryset):
        queryset.update(status='approved')
    approve_schools.short_description = "Approve selected schools"

    def reject_schools(self, request, queryset):
        queryset.update(status='rejected')
    reject_schools.short_description = "Reject selected schools"


# KEEP THESE
admin.site.register(Class)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(Subject)
admin.site.register(Result)
admin.site.register(Teacher)