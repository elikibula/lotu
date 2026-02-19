from django import forms
from .models import Event

class EventForm(forms.ModelForm):
    class Meta:
        model  = Event
        fields = ['title', 'description', 'start', 'end', 'location', 'all_day']
        widgets = {
            'start':       forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'end':         forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-fill datetime fields correctly for edit forms
        if self.instance.pk:
            if self.instance.start:
                self.initial['start'] = self.instance.start.strftime('%Y-%m-%dT%H:%M')
            if self.instance.end:
                self.initial['end'] = self.instance.end.strftime('%Y-%m-%dT%H:%M')