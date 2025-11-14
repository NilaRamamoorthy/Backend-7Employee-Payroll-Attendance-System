from django.contrib.auth.views import LoginView
from django.shortcuts import redirect

class CustomLoginView(LoginView):
    template_name = 'login.html'  # your login template

    def get_success_url(self):
        user = self.request.user
        if user.is_staff:
            return '/hr/'  # HR/Admin dashboard
        else:
            return '/'  # Employee dashboard
