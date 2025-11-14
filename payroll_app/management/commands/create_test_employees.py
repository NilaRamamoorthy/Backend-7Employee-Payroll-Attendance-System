from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from payroll_app.models import Employee
import random

class Command(BaseCommand):
    help = 'Create test employees with user accounts'

    def handle(self, *args, **kwargs):
        num_employees = 5  # change this number if you want more
        for i in range(1, num_employees + 1):
            username = f'emp{i}'
            email = f'{username}@example.com'
            password = 'Test1234'  # default password for testing

            # Create user
            user, created = User.objects.get_or_create(username=username, defaults={'email': email})
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created user: {username} / password: {password}'))
            else:
                self.stdout.write(self.style.WARNING(f'User {username} already exists'))

            # Create employee profile
            emp_id = f'EMP{i:03d}'
            basic_salary = random.randint(3000, 7000)
            employee, emp_created = Employee.objects.get_or_create(
                user=user,
                defaults={'employee_id': emp_id, 'basic_salary': basic_salary, 'is_active': True}
            )
            if emp_created:
                self.stdout.write(self.style.SUCCESS(f'Created employee profile: {emp_id}'))
            else:
                self.stdout.write(self.style.WARNING(f'Employee profile {emp_id} already exists'))

        self.stdout.write(self.style.SUCCESS('Test employees creation completed!'))
