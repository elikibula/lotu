# events/views.py
from django.shortcuts import render, get_object_or_404
from .models import Event
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.views.generic import DetailView
from django.utils import timezone


def calendar(request):
    events = Event.objects.all()  # or .filter(published=True) if you have that field

    events_list = []
    for event in events:
        events_list.append({
            "id": event.id,
            "title": event.title,
            "start": event.start.isoformat(),
            "end": event.end.isoformat() if event.end else None,
            "url": event.get_absolute_url(),
            "allDay": getattr(event, 'all_day', False),  # safe access
            "extendedProps": {
                "description": event.description or "No description available.",
                "location": getattr(event, 'location', "") or "",
                # Add more fields here if you want them in the modal
                # e.g. "category": event.category if you have it
            },
            # optional styling
            # "backgroundColor": "#3788d8",
            # "borderColor": "#285e98",
        })

    context = {
        "events_json": json.dumps(events_list, cls=DjangoJSONEncoder),
    }

    return render(request, "events/calendar.html", context)


class EventDetailView(DetailView):
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'
    slug_field = 'slug'          # optional – if you use slugs
    slug_url_kwarg = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Optional: add related events, etc.
        # context['related_events'] = Event.objects.filter(...).exclude(pk=self.object.pk)
        return context
    
def event_list(request):
    """Display all upcoming events"""
    now = timezone.now()
    upcoming_events = Event.objects.filter(
        start__gte=now
    ).order_by('start')
    
    context = {
        'events': upcoming_events,
    }
    return render(request, 'events/event_list.html', context)

def event_detail(request, pk):
    """Display single event details"""
    event = get_object_or_404(Event, pk=pk)
    
    context = {
        'event': event,
    }
    return render(request, 'events/event_detail.html', context)