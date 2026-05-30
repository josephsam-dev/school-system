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
class ClassAdmin(admin.ModelAdmin):

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "teacher":

            # 🔥 Show all teachers initially (better UX)
            kwargs["queryset"] = Teacher.objects.all()

        return super().formfield_for_foreignkey(db_field, request, **kwargs)
admin.site.register(Class, ClassAdmin)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(Subject)
admin.site.register(Result)
admin.site.register(Teacher)