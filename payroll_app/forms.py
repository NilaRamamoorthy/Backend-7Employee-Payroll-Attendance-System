from django import forms
from .models import LeaveRequest

class AttendanceMarkForm(forms.Form):
    action = forms.ChoiceField(choices=(('login','Login'),('logout','Logout')))

from django import forms
from django.utils import timezone
from .models import LeaveRequest

class LeaveApplyForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['start_date', 'end_date', 'reason']
        widgets = {
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        # Set min attribute for HTML date picker
        self.fields['start_date'].widget = forms.DateInput(
            attrs={'type': 'date', 'class': 'form-control', 'min': today}
        )
        self.fields['end_date'].widget = forms.DateInput(
            attrs={'type': 'date', 'class': 'form-control', 'min': today}
        )

    def clean_start_date(self):
        start_date = self.cleaned_data.get('start_date')
        today = timezone.localdate()
        if start_date < today:
            raise forms.ValidationError("Start date cannot be in the past.")
        return start_date

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date:
            if end_date < start_date:
                raise forms.ValidationError("End date cannot be before start date.")
        return cleaned_data

