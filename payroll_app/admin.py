from django.contrib import admin
from .models import Employee, Attendance, LeaveRequest, Payslip

# Employee
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'user', 'basic_salary', 'is_active')
    search_fields = ('employee_id', 'user__username', 'user__first_name', 'user__last_name')
    list_filter = ('is_active',)
    ordering = ('employee_id',)

# Attendance
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'status', 'login_time', 'logout_time', 'updated_by')
    list_filter = ('status', 'date')
    search_fields = ('employee__employee_id', 'employee__user__username')
    ordering = ('-date',)

# Leave Requests
@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'start_date', 'end_date', 'status', 'applied_on', 'decided_by', 'decided_on')
    list_filter = ('status', 'start_date', 'end_date')
    search_fields = ('employee__employee_id', 'employee__user__username')
    ordering = ('-applied_on',)

# Payslips
@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = ('employee', 'year', 'month', 'net_pay', 'status', 'created_at')
    list_filter = ('status', 'year', 'month')
    search_fields = ('employee__employee_id', 'employee__user__username')
    ordering = ('-year', '-month')
