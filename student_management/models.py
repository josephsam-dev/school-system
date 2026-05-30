
from django.db import models
from django.contrib.auth.hashers import make_password

class School(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    password = models.CharField(max_length=255)

    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )

    def save(self, *args, **kwargs):
        # 🔥 AUTO HASH PASSWORD
        if not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

from smart_selects.db_fields import ChainedForeignKey

class Class(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)

    teacher = ChainedForeignKey(
    "Teacher",
    chained_field="school",
    chained_model_field="school",
    show_all=False,
    auto_choose=True,
    sort=True,
    on_delete=models.SET_NULL,
    null=True,
    blank=True
)

    def __str__(self):
        return self.name

class Student(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    admission_number = models.CharField(max_length=50, unique=True)
    student_class = models.ForeignKey(Class, on_delete=models.CASCADE)

    # 🔥 ADD THIS HERE
    DEPARTMENT_CHOICES = [
        ("Science", "Science"),
        ("Art", "Art"),
        ("Commercial", "Commercial"),
    ]

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        blank=True,
        null=True
    )

    date_of_birth = models.DateField()

    # 🔥 ADD THIS FUNCTION HERE
    def save(self, *args, **kwargs):
        if not self.admission_number:
            prefix = self.school.name[:3].upper()

            last_student = Student.objects.filter(
                school=self.school
            ).order_by('-id').first()

            if last_student and last_student.admission_number:
                last_num = int(last_student.admission_number[-3:])
                new_num = last_num + 1
            else:
                new_num = 1

            self.admission_number = f"{prefix}{str(new_num).zfill(3)}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        unique_together = ['school', 'admission_number']

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=[
            ('Present', 'Present'),
            ('Absent', 'Absent'),
            ('Late', 'Late')
        ]
    )

    def __str__(self):
        return f"{self.student.name} - {self.date} - {self.status}"


class Subject(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    assigned_class = models.ForeignKey(Class, on_delete=models.CASCADE)
    department = models.CharField(max_length=50)  # 🔥 ADD HERE

    class Meta:
        unique_together = ['school', 'name', 'assigned_class']

    def __str__(self):
        return self.name
    

class Result(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(
    "student_management.Subject",
    on_delete=models.CASCADE
)

    ca_score = models.IntegerField()
    exam_score = models.IntegerField()

    teacher_comment = models.TextField(blank=True)
    principal_comment = models.TextField(blank=True)

    term = models.CharField(max_length=20)
    session = models.CharField(max_length=20)

    def total_score(self):
        return self.ca_score + self.exam_score

    def grade(self):
        total = self.total_score()

        if total >= 70:
            return "A"
        elif total >= 60:
            return "B"
        elif total >= 50:
            return "C"
        elif total >= 45:
            return "D"
        elif total >= 40:
            return "E"
        else:
            return "F"


class Teacher(models.Model):
    school = models.ForeignKey("student_management.School", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(null=True, blank=True)
    password = models.CharField(max_length=100)

    class_assigned = models.ForeignKey(
    "student_management.Class",
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="assigned_teachers"  # 🔥 FIX
)
    subjects = models.ManyToManyField('Subject', blank=True)

    class Meta:
        unique_together = ('school', 'email')

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='teacher')

    can_take_attendance = models.BooleanField(default=False)
    can_upload_results = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Parent(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)  
    phone = models.CharField(max_length=20)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.name



level = models.CharField(
    max_length=20,
    choices=[
        ('PRIMARY', 'Primary'),
        ('JSS', 'Junior Secondary'),
        ('SS', 'Senior Secondary')
    ]
)


class TeacherAttendance(models.Model):

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE
    )

    date = models.DateField(
        auto_now_add=True
    )

    clock_in = models.DateTimeField(
        auto_now_add=True
    )

    selfie = models.ImageField(
        upload_to=
        "teacher_attendance/",
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        default="Present"
    )