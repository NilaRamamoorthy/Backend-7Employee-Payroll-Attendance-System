import io
from calendar import monthrange
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from openpyxl import Workbook

def calculate_month_salary(employee, year, month):
    """Basic pro-rata: present_days / total_days * basic_salary"""
    from .models import Attendance
    total_days = monthrange(year, month)[1]
    present_count = Attendance.objects.filter(employee=employee, date__year=year, date__month=month, status='P').count()
    basic = float(employee.basic_salary)
    pro_rated_basic = (present_count / total_days) * basic if total_days else 0.0
    allowances = 0.0
    deductions = 0.0
    net = pro_rated_basic + allowances - deductions
    return {
        'basic': round(pro_rated_basic, 2),
        'allowances': round(allowances, 2),
        'deductions': round(deductions, 2),
        'net': round(net, 2),
        'present_days': present_count,
        'total_days': total_days,
    }

def generate_payslip_pdf(payslip):
    """Return BytesIO buffer containing a simple payslip PDF."""
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    margin = 50
    y = height - margin
    p.setFont("Helvetica-Bold", 14)
    p.drawString(margin, y, f"Payslip - {payslip.employee.user.get_full_name()}")
    y -= 30
    p.setFont("Helvetica", 11)
    p.drawString(margin, y, f"Employee ID: {payslip.employee.employee_id}")
    y -= 18
    p.drawString(margin, y, f"Month/Year: {payslip.month}/{payslip.year}")
    y -= 18
    p.drawString(margin, y, f"Basic: {payslip.basic}")
    y -= 18
    p.drawString(margin, y, f"Allowances: {payslip.allowances}")
    y -= 18
    p.drawString(margin, y, f"Deductions: {payslip.deductions}")
    y -= 18
    p.setFont("Helvetica-Bold", 12)
    p.drawString(margin, y, f"Net Pay: {payslip.net_pay}")
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

def generate_payslips_excel(payslip_qs):
    wb = Workbook()
    ws = wb.active
    ws.append(['Employee', 'Employee ID', 'Year', 'Month', 'Basic', 'Allowances', 'Deductions', 'Net Pay', 'Status'])
    for p in payslip_qs:
        ws.append([p.employee.user.get_full_name(), p.employee.employee_id, p.year, p.month,
                   float(p.basic), float(p.allowances), float(p.deductions), float(p.net_pay), p.status])
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
