from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from ..models import Employee, Attendance, LeaveRequest
from ..forms import AttendanceMarkForm, LeaveApplyForm

from django.shortcuts import redirect

@login_required
def dashboard(request):
    # Redirect admin/staff users to HR dashboard
    if request.user.is_staff:
        return redirect('payroll_app:hr_dashboard')  # <-- use HR dashboard URL name

    emp = get_object_or_404(Employee, user=request.user)
    today = timezone.localdate()
    attendances = Attendance.objects.filter(employee=emp, date__month=today.month, date__year=today.year).order_by('date')
    leaves = LeaveRequest.objects.filter(employee=emp).order_by('-applied_on')[:10]
    return render(request, 'employee/dashboard.html', {'employee': emp, 'attendances': attendances, 'leaves': leaves})

@login_required
def mark_attendance(request):
    emp = get_object_or_404(Employee, user=request.user)
    if request.method == 'POST':
        form = AttendanceMarkForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            today = timezone.localdate()
            att, created = Attendance.objects.get_or_create(employee=emp, date=today, defaults={'status':'P'})
            if action == 'login':
                att.login_time = timezone.localtime().time()
                att.status = 'P'
            else:  # logout
                att.logout_time = timezone.localtime().time()
            att.save()
            return redirect('payroll_app:employee_dashboard')
    else:
        form = AttendanceMarkForm()
    return render(request, 'employee/attendance_mark.html', {'form': form})

@login_required
def apply_leave(request):
    emp = get_object_or_404(Employee, user=request.user)
    if request.method == 'POST':
        form = LeaveApplyForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = emp
            leave.status = 'PENDING'
            leave.save()
            return redirect('payroll_app:leave_list')
    else:
        form = LeaveApplyForm()
    return render(request, 'employee/leave_apply.html', {'form': form})

@login_required
def leave_list(request):
    emp = get_object_or_404(Employee, user=request.user)
    leaves = LeaveRequest.objects.filter(employee=emp).order_by('-applied_on')
    return render(request, 'employee/leave_list.html', {'leaves': leaves})
