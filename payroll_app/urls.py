# payroll_app/urls.py

from django.urls import path
from .views import employee_views, admin_views, payslip_views
from django.contrib.auth import views as auth_views
from .views.login_views import CustomLoginView

app_name = 'payroll_app'

urlpatterns = [
    # LOGIN / LOGOUT
    # path('login/', CustomLoginView.as_view(), name='login'),
    # path('logout/', auth_views.LogoutView.as_view(next_page='payroll_app:login'), name='logout'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    # Employee views
    path('', employee_views.dashboard, name='employee_dashboard'),
    path('attendance/mark/', employee_views.mark_attendance, name='mark_attendance'),
    path('leaves/apply/', employee_views.apply_leave, name='apply_leave'),
    path('leaves/', employee_views.leave_list, name='leave_list'),
    path('payslips/', payslip_views.employee_payslip_list, name='employee_payslip_list'),
    path('payslip/<int:payslip_id>/download/', payslip_views.download_payslip, name='download_payslip'),

    # HR / Admin views (protected with is_staff checks in views)
    path('hr/', admin_views.hr_dashboard, name='hr_dashboard'),  # HR dashboard: list employees + leave notifications
    path('hr/generate/<int:employee_id>/', admin_views.generate_payslips_view, name='admin_generate_payslips'),
    path('hr/payslips/', admin_views.payslip_list_admin, name='admin_payslip_list'),
    path('hr/leave/requests/', admin_views.leave_requests_list, name='admin_leave_requests'),
    path('hr/leave/<int:pk>/decide/', admin_views.decide_leave, name='admin_decide_leave'),
    path('hr/attendance/<int:pk>/edit/', admin_views.edit_attendance, name='admin_edit_attendance'),
]
