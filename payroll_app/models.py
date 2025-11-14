from django.db import models
from django.contrib.auth.models import User

ATT_STATUS = (
    ('P', 'Present'),
    ('A', 'Absent'),
    ('L', 'On Leave'),
)

LEAVE_STATUS = (
    ('PENDING', 'Pending'),
    ('APPROVED', 'Approved'),
    ('REJECTED', 'Rejected'),
)

class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    employee_id = models.CharField(max_length=30, unique=True)
    joining_date = models.DateField(null=True, blank=True)
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.employee_id})"

    class Meta:
        ordering = ['employee_id']


class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=1, choices=ATT_STATUS, default='A')
    login_time = models.TimeField(null=True, blank=True)
    logout_time = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='attendance_updates')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('employee', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee} - {self.date} - {self.get_status_display()}"


class LeaveRequest(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    applied_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=LEAVE_STATUS, default='PENDING')
    decided_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='leave_decisions')
    decided_on = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-applied_on']

    def __str__(self):
        return f"{self.employee} ({self.start_date}→{self.end_date}) - {self.status}"


from django.db import models
from django.utils import timezone

class Payslip(models.Model):
    DRAFT = 'DRAFT'
    FINAL = 'FINAL'
    STATUS_CHOICES = [(DRAFT, 'Draft'), (FINAL, 'Final')]

    employee = models.ForeignKey('Employee', on_delete=models.CASCADE)
    year = models.IntegerField()
    month = models.IntegerField()
    basic = models.FloatField(default=0)
    allowances = models.FloatField(default=0)
    deductions = models.FloatField(default=0)
    net_pay = models.FloatField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    pdf = models.FileField(upload_to='payslips/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)  # <- THIS
    updated_at = models.DateTimeField(auto_now=True)      # <- optional
