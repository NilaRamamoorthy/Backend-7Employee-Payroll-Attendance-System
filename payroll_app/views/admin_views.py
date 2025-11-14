from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test, login_required
from django.utils import timezone
from django.http import HttpResponse, HttpResponseForbidden
from ..models import Employee, Attendance, LeaveRequest, Payslip
from ..utils import calculate_month_salary, generate_payslip_pdf, generate_payslips_excel
from django.core.files.base import ContentFile

def is_admin(user):
    return user.is_staff

@login_required
@user_passes_test(is_admin)
def leave_requests_list(request):
    qs = LeaveRequest.objects.filter(status='PENDING').order_by('applied_on')
    return render(request, 'admin/leave_manage.html', {'requests': qs})

@login_required
@user_passes_test(is_admin)
def decide_leave(request, pk):
    lr = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            lr.status = 'APPROVED'
        elif action == 'reject':
            lr.status = 'REJECTED'
        lr.decided_by = request.user
        lr.decided_on = timezone.now()
        lr.save()

        # Update Attendance for approved leaves
        if lr.status == 'APPROVED':
            current = lr.start_date
            while current <= lr.end_date:
                Attendance.objects.update_or_create(
                    employee=lr.employee,
                    date=current,
                    defaults={'status':'L', 'updated_by': request.user}
                )
                current += timezone.timedelta(days=1)

        # Return JSON if AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'id': lr.id, 'status': lr.status})

        return redirect('payroll_app:admin_leave_requests')

    return render(request, 'admin/leave_decide.html', {'leave': lr})


@login_required
@user_passes_test(is_admin)
def edit_attendance(request, pk):
    att = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        att.status = status
        att.updated_by = request.user
        att.save()
        return redirect('payroll_app:employee_dashboard')
    return render(request, 'admin/attendance_edit.html', {'attendance': att})

# payroll_app/views/admin_views.py
@login_required
@user_passes_test(lambda u: u.is_staff)
def generate_payslips_view(request, employee_id=None):
    if employee_id:
        emp = get_object_or_404(Employee, id=employee_id)
        employees = [emp]
    else:
        employees = Employee.objects.filter(is_active=True)

    if request.method == 'POST':
        year = int(request.POST.get('year'))
        month = int(request.POST.get('month'))
        created = []
        for emp in employees:
            calc = calculate_month_salary(emp, year, month)
            payslip, _ = Payslip.objects.get_or_create(
                employee=emp, year=year, month=month,
                defaults={'basic': calc['basic'], 'allowances': calc['allowances'],
                          'deductions': calc['deductions'], 'net_pay': calc['net'], 'status': Payslip.DRAFT}
            )
            payslip.basic = calc['basic']
            payslip.allowances = calc['allowances']
            payslip.deductions = calc['deductions']
            payslip.net_pay = calc['net']
            buffer = generate_payslip_pdf(payslip)
            payslip.pdf.save(f"payslip_{emp.employee_id}_{month}_{year}.pdf", ContentFile(buffer.read()), save=False)
            payslip.save()
            created.append(payslip)

        return render(request, 'admin/generate_done.html', {'created': created, 'month': month, 'year': year})

    return render(request, 'admin/payslip_generate.html', {'employees': employees})


from django.shortcuts import render
from ..models import Payslip

def payslip_list_admin(request):
    payslips = Payslip.objects.all().order_by('-created_at')
    return render(request, 'admin/payslips_list.html', {'payslips': payslips})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test, login_required
from ..models import Employee, LeaveRequest

def is_admin(user):
    return user.is_staff

from django.shortcuts import render
from ..models import Employee, LeaveRequest

@login_required
@user_passes_test(lambda u: u.is_staff)
def hr_dashboard(request):
    employees = Employee.objects.filter(is_active=True)
    pending_leaves = LeaveRequest.objects.filter(status='PENDING').order_by('applied_on')
    context = {
        'employees': employees,
        'pending_leaves': pending_leaves,
    }
    return render(request, 'admin/hr_dashboard.html', context)

