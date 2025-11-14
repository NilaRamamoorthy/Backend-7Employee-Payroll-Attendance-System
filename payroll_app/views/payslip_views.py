from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from ..models import Payslip

@login_required
def employee_payslip_list(request):
    payslips = Payslip.objects.filter(employee__user=request.user).order_by('-year','-month')
    return render(request, 'employee/payslip_list.html', {'payslips': payslips})

@login_required
def download_payslip(request, payslip_id):
    p = get_object_or_404(Payslip, id=payslip_id)
    # only employee owner or admin can download
    if request.user != p.employee.user and not request.user.is_staff:
        return HttpResponseForbidden("Not allowed")
    if p.pdf:
        response = HttpResponse(p.pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename=payslip_{p.employee.employee_id}_{p.month}_{p.year}.pdf'
        return response
    return HttpResponse("No PDF available", status=404)
