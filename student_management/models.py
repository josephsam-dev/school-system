from django.db import models


class School(models.Model):

    name = models.CharField(max_length=200)
    slug = models.SlugField(null=True, blank=True)
    address = models.TextField()
    logo = models.ImageField(upload_to="school_logos/", blank=True)

    def __str__(self):
        return self.name


class Class(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Student(models.Model):
    school = models.ForeignKey("student_management.School", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    admission_number = models.CharField(max_length=50, unique=True)
    
    date_of_birth = models.DateField()

    def __str__(self):
        return self.name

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
    name = models.CharField(max_length=100)
    assigned_class = models.ForeignKey(Class, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Result(models.Model):

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)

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
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)

    assigned_class = models.ForeignKey(
        'Class',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='teacher')

    

